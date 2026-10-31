# # app/screens/fatigue/single/components/results/calculation_pipeline.py
# """
# Enhanced Calculation Pipeline Visualization.

# Rich, interactive visualization showing the calculation flow with:
# - Visual stage indicators with animated connections
# - Detailed formula displays with term explanations
# - Mini SVG diagrams for each stage
# - Real-time values from analysis results
# - Professional, polished design
# """

# from typing import Optional, Dict, Any, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState

# logger = logging.getLogger(__name__)


# class CalculationPipeline:
#     """Enhanced pipeline visualization with rich content."""
    
#     # Stage definitions with colors
#     STAGES = [
#         {
#             'id': 'histogram',
#             'icon': 'bar_chart',
#             'title': 'Load Histogram',
#             'subtitle': 'Fatigue Loading Input',
#             'color': '#3b82f6',  # Blue
#             'bg': '#dbeafe',
#         },
#         {
#             'id': 'sif',
#             'icon': 'bolt',
#             'title': 'Stress Intensity',
#             'subtitle': 'ΔK Calculation',
#             'color': '#8b5cf6',  # Purple
#             'bg': '#ede9fe',
#         },
#         {
#             'id': 'growth',
#             'icon': 'trending_up',
#             'title': 'Crack Growth',
#             'subtitle': 'Paris Law Integration',
#             'color': '#f59e0b',  # Amber
#             'bg': '#fef3c7',
#         },
#         {
#             'id': 'fad',
#             'icon': 'gps_fixed',
#             'title': 'FAD Assessment',
#             'subtitle': 'BS7910 Failure Check',
#             'color': '#10b981',  # Green
#             'bg': '#d1fae5',
#         },
#         {
#             'id': 'life',
#             'icon': 'flag',
#             'title': 'Life Prediction',
#             'subtitle': 'Final Result',
#             'color': '#ef4444',  # Red
#             'bg': '#fee2e2',
#         },
#     ]
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._active_stage: Optional[str] = None
#         self._stage_buttons: Dict[str, ui.button] = {}
#         self._detail_container: Optional[ui.element] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the pipeline UI."""
#         # Add custom styles
#         ui.add_head_html('''
#         <style>
#             .pipeline-stage {
#                 transition: all 0.3s ease;
#             }
#             .pipeline-stage:hover {
#                 transform: translateY(-2px);
#             }
#             .pipeline-stage.active {
#                 transform: scale(1.05);
#                 box-shadow: 0 8px 25px -5px rgba(0,0,0,0.2);
#             }
#             .pipeline-connector {
#                 background: linear-gradient(90deg, #cbd5e1 0%, #94a3b8 50%, #cbd5e1 100%);
#                 background-size: 200% 100%;
#                 animation: shimmer 2s infinite;
#             }
#             @keyframes shimmer {
#                 0% { background-position: 200% 0; }
#                 100% { background-position: -200% 0; }
#             }
#             .formula-box {
#                 font-family: 'Cambria Math', 'Times New Roman', serif;
#                 letter-spacing: 0.5px;
#             }
#             .stage-detail-card {
#                 animation: slideIn 0.3s ease;
#             }
#             @keyframes slideIn {
#                 from { opacity: 0; transform: translateY(-10px); }
#                 to { opacity: 1; transform: translateY(0); }
#             }
#         </style>
#         ''')
        
#         with ui.expansion(
#             'Calculation Pipeline',
#             icon='account_tree',
#             value=False
#         ).classes('w-full bg-slate-50') as self._expansion:
            
#             with ui.column().classes('w-full gap-4 p-4'):
#                 # Pipeline stages row
#                 self._build_pipeline_row()
                
#                 # Detail container
#                 self._detail_container = ui.column().classes('w-full')
#                 self._show_default_content()
    
#     def _build_pipeline_row(self):
#         """Build the horizontal pipeline with stages."""
#         with ui.row().classes('w-full justify-center items-center gap-0 py-4'):
#             for i, stage in enumerate(self.STAGES):
#                 # Stage button
#                 with ui.column().classes('items-center'):
#                     btn = ui.button(
#                         on_click=lambda s=stage['id']: self._on_stage_click(s)
#                     ).classes(
#                         'pipeline-stage w-20 h-20 rounded-2xl shadow-lg'
#                     ).props('flat')
                    
#                     # Icon inside button
#                     with btn:
#                         ui.icon(stage['icon']).classes('text-3xl')
                    
#                     # Apply initial style
#                     btn.style(f'''
#                         background-color: {stage['bg']};
#                         color: {stage['color']};
#                     ''')
                    
#                     self._stage_buttons[stage['id']] = btn
                    
#                     # Labels below
#                     ui.label(stage['title']).classes('text-xs font-semibold text-slate-700 mt-2')
#                     ui.label(stage['subtitle']).classes('text-xs text-slate-400')
                
#                 # Connector (except after last)
#                 if i < len(self.STAGES) - 1:
#                     with ui.column().classes('items-center mx-2'):
#                         ui.html('''
#                             <div class="pipeline-connector w-12 h-1 rounded-full"></div>
#                         ''')
    
#     def _on_stage_click(self, stage_id: str):
#         """Handle stage click."""
#         # Update active state
#         prev_active = self._active_stage
        
#         if self._active_stage == stage_id:
#             self._active_stage = None
#         else:
#             self._active_stage = stage_id
        
#         # Update button styles
#         for sid, btn in self._stage_buttons.items():
#             stage = next(s for s in self.STAGES if s['id'] == sid)
#             if sid == self._active_stage:
#                 btn.style(f'''
#                     background-color: {stage['color']};
#                     color: white;
#                 ''')
#                 btn.classes(add='active')
#             else:
#                 btn.style(f'''
#                     background-color: {stage['bg']};
#                     color: {stage['color']};
#                 ''')
#                 btn.classes(remove='active')
        
#         # Update content
#         self._detail_container.clear()
#         if self._active_stage:
#             self._show_stage_detail(self._active_stage)
#         else:
#             self._show_default_content()
    
#     def _show_default_content(self):
#         """Show default hint when no stage selected."""
#         with self._detail_container:
#             with ui.row().classes('w-full justify-center py-6'):
#                 ui.icon('touch_app').classes('text-4xl text-slate-300 mr-2')
#                 ui.label('Click any stage above to explore the calculation methodology').classes(
#                     'text-slate-400 italic'
#                 )
    
#     def _show_stage_detail(self, stage_id: str):
#         """Show detailed content for a stage."""
#         with self._detail_container:
#             if stage_id == 'histogram':
#                 self._render_histogram_stage()
#             elif stage_id == 'sif':
#                 self._render_sif_stage()
#             elif stage_id == 'growth':
#                 self._render_growth_stage()
#             elif stage_id == 'fad':
#                 self._render_fad_stage()
#             elif stage_id == 'life':
#                 self._render_life_stage()
    
#     # =======================================================================
#     # STAGE RENDERERS
#     # =======================================================================
    
#     def _render_histogram_stage(self):
#         """Render histogram stage details."""
#         stage = self.STAGES[0]
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Diagram + Description
#                 with ui.column().classes('flex-grow gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('Fatigue loading spectrum from operational data').classes('text-sm text-slate-500')
                    
#                     # Mini histogram diagram
#                     ui.html(self._get_histogram_svg()).classes('w-full')
                    
#                     # Description
#                     with ui.column().classes('gap-2'):
#                         ui.label('Input Processing:').classes('font-semibold text-slate-700')
#                         with ui.row().classes('gap-4'):
#                             with ui.column().classes('gap-1'):
#                                 ui.html('<span class="text-blue-600 font-semibold">VIV</span>').classes('text-sm')
#                                 ui.label('Vortex-Induced Vibration cycles from current flow').classes('text-xs text-slate-500')
#                             with ui.column().classes('gap-1'):
#                                 ui.html('<span class="text-purple-600 font-semibold">WM</span>').classes('text-sm')
#                                 ui.label('Wave Motion cycles from surface loading').classes('text-xs text-slate-500')
                        
#                         ui.label(
#                             'Combined into stress-range bins with cycle counts per year. '
#                             'Grouped by water depth and fatigue zone (A-E) per DNV-RP-F105.'
#                         ).classes('text-sm text-slate-600 mt-2')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Input Values').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     histogram = self._state.histogram
#                     session = self._state.session
                    
#                     # Total cycles
#                     cycles = '--'
#                     if histogram and hasattr(histogram, 'total_cycles'):
#                         cycles = f'{histogram.total_cycles:,.0f}'
#                     self._value_row('Total Cycles/Year', cycles, icon='repeat')
                    
#                     # Stress bins
#                     bins = '--'
#                     if histogram and hasattr(histogram, 'num_bins'):
#                         bins = str(histogram.num_bins)
#                     self._value_row('Stress Range Bins', bins, icon='view_week')
                    
#                     # Water depth
#                     depth = '--'
#                     if session and session.water_depth_ft:
#                         depth = f'{int(session.water_depth_ft):,} ft'
#                     self._value_row('Water Depth', depth, icon='waves')
                    
#                     # Zone
#                     zone = '--'
#                     if histogram and hasattr(histogram, 'zone'):
#                         z = histogram.zone
#                         zone = z.value if hasattr(z, 'value') else str(z)
#                     self._value_row('Fatigue Zone', zone, icon='location_on')
    
#     def _render_sif_stage(self):
#         """Render stress intensity factor stage."""
#         stage = self.STAGES[1]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formula + Description
#                 with ui.column().classes('flex-grow gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('Crack tip stress field characterization').classes('text-sm text-slate-500')
                    
#                     # Formula box
#                     with ui.card().classes('bg-purple-50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-2xl text-slate-800 mb-3">
#                                 K = Y · σ · √(πa) · M<sub>k</sub>
#                             </div>
#                         ''')
                        
#                         # Terms grid
#                         with ui.row().classes('gap-6 flex-wrap'):
#                             self._formula_term('Y', 'Geometry correction factor', 'Accounts for finite width, crack shape')
#                             self._formula_term('σ', 'Applied stress', 'From histogram stress ranges')
#                             self._formula_term('a', 'Crack depth', 'Semi-elliptical crack dimension')
#                             self._formula_term('M<sub>k</sub>', 'Weld magnification', 'BS7910 Annex M for weld toe')
                    
#                     # Additional info
#                     with ui.row().classes('gap-4 mt-2'):
#                         with ui.card().classes('flex-1 bg-slate-50 p-3'):
#                             ui.label('Reference').classes('text-xs font-semibold text-slate-500')
#                             ui.label('BS7910:2015 Annex M').classes('text-sm text-slate-700')
#                             ui.label('Stress intensity solutions for surface cracks').classes('text-xs text-slate-400')
#                         with ui.card().classes('flex-1 bg-slate-50 p-3'):
#                             ui.label('Geometry').classes('text-xs font-semibold text-slate-500')
#                             ui.label('Cylinder with circumferential weld').classes('text-sm text-slate-700')
#                             ui.label('Internal surface-breaking crack at weld toe').classes('text-xs text-slate-400')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Calculated Values').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     # Get values from result
#                     paris = result.paris_law if result and hasattr(result, 'paris_law') else None
#                     history = result.history if result and hasattr(result, 'history') else None
                    
#                     # Threshold
#                     dk_th = '--'
#                     if paris and hasattr(paris, 'delta_K_th'):
#                         dk_th = f'{paris.delta_K_th:.0f} MPa√mm'
#                     self._value_row('Threshold ΔK_th', dk_th, icon='horizontal_rule')
                    
#                     # Max ΔK
#                     dk_max = '--'
#                     if history and hasattr(history, 'delta_K_values'):
#                         dk_vals = history.delta_K_values
#                         if dk_vals is not None and len(dk_vals) > 0:
#                             dk_max = f'{max(dk_vals):.0f} MPa√mm'
#                     self._value_row('Maximum ΔK', dk_max, icon='arrow_upward')
                    
#                     # Status indicator
#                     ui.separator().classes('my-2')
#                     if paris and hasattr(paris, 'delta_K_th'):
#                         with ui.row().classes('items-center gap-2'):
#                             ui.icon('check_circle').classes('text-green-500')
#                             ui.label('Above threshold -> Active growth').classes('text-xs text-slate-600')
    
#     def _render_growth_stage(self):
#         """Render crack growth stage."""
#         stage = self.STAGES[2]
#         result = self._state.analysis
#         session = self._state.session
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formula + Diagram
#                 with ui.column().classes('flex-grow gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('Cycle-by-cycle crack propagation').classes('text-sm text-slate-500')
                    
#                     # Formula box
#                     with ui.card().classes('bg-amber-50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-2xl text-slate-800 mb-3">
#                                 da/dN = C · ΔK<sup>m</sup>
#                             </div>
#                         ''')
                        
#                         with ui.row().classes('gap-6 flex-wrap'):
#                             self._formula_term('da/dN', 'Growth rate', 'mm per cycle')
#                             self._formula_term('C, m', 'Paris constants', 'Material & environment dependent')
#                             self._formula_term('ΔK', 'SIF range', 'K_max - K_min per cycle')
                    
#                     # Two-stage law explanation
#                     with ui.card().classes('bg-slate-50 p-3 mt-2'):
#                         ui.label('Two-Stage Paris Law').classes('font-semibold text-slate-700 text-sm')
#                         with ui.row().classes('gap-4 mt-2'):
#                             with ui.column().classes('gap-1'):
#                                 ui.html('<span class="text-amber-600 font-mono text-sm">Stage A: ΔK < ΔK_T</span>')
#                                 ui.label('Lower growth rate region').classes('text-xs text-slate-500')
#                             with ui.column().classes('gap-1'):
#                                 ui.html('<span class="text-orange-600 font-mono text-sm">Stage B: ΔK ≥ ΔK_T</span>')
#                                 ui.label('Higher growth rate region').classes('text-xs text-slate-500')
#                         ui.label(
#                             'Transition ΔK_T and constants from BS7910 Table 8.1 for marine environment with CP.'
#                         ).classes('text-xs text-slate-400 mt-2')
                
#                 # Right: Crack dimensions
#                 with ui.card().classes('w-64 bg-slate-50'):
#                     ui.label('Crack Evolution').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     # Get initial crack from session
#                     initial_a = None
#                     initial_2c = None
#                     if session:
#                         a_in = getattr(session, 'initial_crack_depth_in', None)
#                         c2_in = getattr(session, 'initial_crack_length_in', None)
#                         if a_in:
#                             initial_a = a_in * 25.4
#                         if c2_in:
#                             initial_2c = c2_in * 25.4
                    
#                     # Get final crack from result
#                     final_a = getattr(result, 'final_a_mm', None) if result else None
#                     final_2c = getattr(result, 'final_2c_mm', None) if result else None
                    
#                     # Initial
#                     ui.label('Initial State').classes('text-xs text-slate-400 mt-1')
#                     if initial_a and initial_2c:
#                         with ui.row().classes('items-baseline gap-2'):
#                             ui.label(f'a = {initial_a:.2f}').classes('font-mono text-sm')
#                             ui.label(f'2c = {initial_2c:.2f}').classes('font-mono text-sm')
#                             ui.label('mm').classes('text-xs text-slate-400')
#                     else:
#                         ui.label('--').classes('text-slate-400')
                    
#                     # Arrow
#                     ui.icon('arrow_downward').classes('text-amber-500 my-2')
                    
#                     # Final
#                     ui.label('Final State').classes('text-xs text-slate-400')
#                     if final_a and final_2c:
#                         with ui.row().classes('items-baseline gap-2'):
#                             ui.label(f'a = {final_a:.2f}').classes('font-mono text-sm font-bold text-amber-700')
#                             ui.label(f'2c = {final_2c:.2f}').classes('font-mono text-sm font-bold text-amber-700')
#                             ui.label('mm').classes('text-xs text-slate-400')
                        
#                         # Growth percentage
#                         if initial_a and initial_a > 0:
#                             growth_a = ((final_a - initial_a) / initial_a) * 100
#                             growth_2c = ((final_2c - initial_2c) / initial_2c) * 100 if initial_2c else 0
#                             ui.separator().classes('my-2')
#                             with ui.row().classes('gap-4'):
#                                 with ui.column().classes('items-center'):
#                                     ui.label(f'+{growth_a:.0f}%').classes('text-lg font-bold text-amber-600')
#                                     ui.label('Depth').classes('text-xs text-slate-400')
#                                 with ui.column().classes('items-center'):
#                                     ui.label(f'+{growth_2c:.0f}%').classes('text-lg font-bold text-amber-600')
#                                     ui.label('Length').classes('text-xs text-slate-400')
#                     else:
#                         ui.label('--').classes('text-slate-400')
    
#     def _render_fad_stage(self):
#         """Render FAD assessment stage."""
#         stage = self.STAGES[3]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formula + Diagram
#                 with ui.column().classes('flex-grow gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('Structural integrity evaluation').classes('text-sm text-slate-500')
                    
#                     # Formula box
#                     with ui.card().classes('bg-green-50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-xl text-slate-800 mb-3">
#                                 K<sub>r</sub> = K<sub>I</sub> / K<sub>mat</sub> &nbsp;&nbsp;&nbsp;&nbsp;
#                                 L<sub>r</sub> = σ<sub>ref</sub> / σ<sub>Y</sub>
#                             </div>
#                         ''')
                        
#                         with ui.row().classes('gap-6 flex-wrap'):
#                             self._formula_term('K<sub>r</sub>', 'Fracture ratio', 'Applied K / Toughness')
#                             self._formula_term('L<sub>r</sub>', 'Load ratio', 'Ref. stress / Yield')
#                             self._formula_term('K<sub>mat</sub>', 'Toughness', 'Material fracture resistance')
                    
#                     # Mini FAD diagram
#                     ui.html(self._get_fad_svg(result)).classes('w-full mt-2')
                    
#                     # Explanation
#                     with ui.row().classes('gap-2 items-start mt-2'):
#                         ui.icon('info').classes('text-slate-400')
#                         ui.label(
#                             'Assessment point (Lr, Kr) plotted on FAD curve. Points inside the curve are safe; '
#                             'crossing the boundary indicates failure by fracture or plastic collapse.'
#                         ).classes('text-sm text-slate-500')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Assessment Point').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     # Get FAD values
#                     kr = getattr(result, 'final_Kr', None) if result else None
#                     lr = getattr(result, 'final_Lr', None) if result else None
#                     failure_mode = getattr(result, 'failure_mode', None) if result else None
                    
#                     # Kr value
#                     kr_str = f'{kr:.3f}' if kr is not None else '--'
#                     self._value_row('Final Kr', kr_str, icon='radio_button_checked')
                    
#                     # Lr value
#                     lr_str = f'{lr:.3f}' if lr is not None else '--'
#                     self._value_row('Final Lr', lr_str, icon='radio_button_checked')
                    
#                     # Status
#                     ui.separator().classes('my-2')
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         if fm_str == 'FAD_EXCEEDED':
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('cancel').classes('text-red-500 text-xl')
#                                 with ui.column().classes('gap-0'):
#                                     ui.label('Outside FAD').classes('font-semibold text-red-600')
#                                     ui.label('Failure predicted').classes('text-xs text-slate-500')
#                         else:
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('check_circle').classes('text-green-500 text-xl')
#                                 with ui.column().classes('gap-0'):
#                                     ui.label('Inside FAD').classes('font-semibold text-green-600')
#                                     ui.label('Structure is safe').classes('text-xs text-slate-500')
    
#     def _render_life_stage(self):
#         """Render life prediction stage."""
#         stage = self.STAGES[4]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Explanation
#                 with ui.column().classes('flex-grow gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('Time to failure determination').classes('text-sm text-slate-500')
                    
#                     # Termination criteria
#                     with ui.card().classes('bg-red-50 p-4'):
#                         ui.label('Analysis Termination Criteria').classes('font-semibold text-slate-700 mb-3')
                        
#                         criteria = [
#                             ('gps_fixed', 'FAD Exceeded', 'Assessment point crosses FAD boundary', '#ef4444'),
#                             ('height', 'Through-Wall', 'Crack depth reaches wall thickness', '#f59e0b'),
#                             ('schedule', 'Max Years', 'Analysis period completed (stable)', '#22c55e'),
#                             ('crop_square', 'Geometry Limit', 'Crack exceeds geometric constraints', '#64748b'),
#                         ]
                        
#                         with ui.column().classes('gap-2'):
#                             for icon, title, desc, color in criteria:
#                                 with ui.row().classes('items-center gap-3'):
#                                     ui.icon(icon).classes('text-lg').style(f'color: {color}')
#                                     with ui.column().classes('gap-0'):
#                                         ui.label(title).classes('font-medium text-sm text-slate-700')
#                                         ui.label(desc).classes('text-xs text-slate-500')
                    
#                     # Interpretation
#                     failure_mode = getattr(result, 'failure_mode', None) if result else None
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         interpretations = {
#                             'FAD_EXCEEDED': 'Analysis terminated when the crack reached critical size for fracture. The structure would fail by brittle fracture or plastic collapse.',
#                             'CRACK_THROUGH': 'Crack penetrated through the wall thickness. This would result in leakage.',
#                             'STABLE': 'Crack remained stable throughout the analysis period. Structure is safe for the analyzed duration.',
#                             'MAX_YEARS': 'Analysis reached maximum years without failure. Consider extending analysis period.',
#                         }
#                         interpretation = interpretations.get(fm_str, '')
#                         if interpretation:
#                             with ui.card().classes('bg-slate-50 p-3 mt-2'):
#                                 ui.icon('lightbulb').classes('text-amber-500')
#                                 ui.label(interpretation).classes('text-sm text-slate-600 mt-1')
                
#                 # Right: Results
#                 with ui.card().classes('w-64 bg-slate-50'):
#                     ui.label('Final Result').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     life = getattr(result, 'remaining_life_years', None) if result else None
#                     failure_mode = getattr(result, 'failure_mode', None) if result else None
#                     a_over_B = getattr(result, 'a_over_B', None) if result else None
                    
#                     # Life - big display
#                     with ui.column().classes('items-center py-4'):
#                         if life is not None:
#                             ui.label(f'{life:.1f}').classes('text-5xl font-bold text-red-500')
#                             ui.label('years').classes('text-sm text-slate-500')
#                         else:
#                             ui.label('--').classes('text-4xl text-slate-300')
                    
#                     ui.separator().classes('my-2')
                    
#                     # Failure mode
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         fm_display = {
#                             'FAD_EXCEEDED': ('FAD Exceeded', '#ef4444'),
#                             'CRACK_THROUGH': ('Through-Wall', '#f59e0b'),
#                             'STABLE': ('Stable', '#22c55e'),
#                             'MAX_YEARS': ('Max Years', '#22c55e'),
#                             'GEOMETRY_LIMIT': ('Geometry Limit', '#64748b'),
#                         }.get(fm_str, (fm_str, '#64748b'))
                        
#                         with ui.row().classes('items-center gap-2'):
#                             ui.html(f'<div style="width:8px;height:8px;border-radius:50%;background:{fm_display[1]}"></div>')
#                             ui.label(fm_display[0]).classes('font-semibold').style(f'color: {fm_display[1]}')
                    
#                     # a/WT
#                     if a_over_B is not None:
#                         ui.separator().classes('my-2')
#                         self._value_row('Final a/WT', f'{a_over_B * 100:.1f}%', icon='straighten')
    
#     # =======================================================================
#     # HELPERS
#     # =======================================================================
    
#     def _value_row(self, label: str, value: str, icon: str = None):
#         """Create a label-value row with optional icon."""
#         with ui.row().classes('w-full justify-between items-center py-1'):
#             with ui.row().classes('items-center gap-2'):
#                 if icon:
#                     ui.icon(icon).classes('text-sm text-slate-400')
#                 ui.label(label).classes('text-sm text-slate-600')
#             ui.label(value).classes('text-sm font-semibold text-slate-800')
    
#     def _formula_term(self, symbol: str, name: str, desc: str):
#         """Create a formula term explanation."""
#         with ui.column().classes('gap-0'):
#             ui.html(f'<span class="font-mono text-slate-800 font-semibold">{symbol}</span>').classes('text-sm')
#             ui.label(name).classes('text-xs font-medium text-slate-600')
#             ui.label(desc).classes('text-xs text-slate-400')
    
#     def _get_histogram_svg(self) -> str:
#         """Generate mini histogram SVG diagram."""
#         return '''
#         <svg width="100%" height="80" viewBox="0 0 300 80" xmlns="http://www.w3.org/2000/svg">
#             <!-- Background -->
#             <rect width="300" height="80" fill="#f8fafc" rx="4"/>
            
#             <!-- Axes -->
#             <line x1="40" y1="65" x2="280" y2="65" stroke="#94a3b8" stroke-width="1"/>
#             <line x1="40" y1="15" x2="40" y2="65" stroke="#94a3b8" stroke-width="1"/>
            
#             <!-- Bars (VIV) -->
#             <rect x="50" y="45" width="15" height="20" fill="#3b82f6" opacity="0.8"/>
#             <rect x="70" y="35" width="15" height="30" fill="#3b82f6" opacity="0.8"/>
#             <rect x="90" y="25" width="15" height="40" fill="#3b82f6" opacity="0.8"/>
#             <rect x="110" y="40" width="15" height="25" fill="#3b82f6" opacity="0.8"/>
#             <rect x="130" y="50" width="15" height="15" fill="#3b82f6" opacity="0.8"/>
            
#             <!-- Bars (WM) -->
#             <rect x="160" y="50" width="15" height="15" fill="#8b5cf6" opacity="0.8"/>
#             <rect x="180" y="35" width="15" height="30" fill="#8b5cf6" opacity="0.8"/>
#             <rect x="200" y="20" width="15" height="45" fill="#8b5cf6" opacity="0.8"/>
#             <rect x="220" y="30" width="15" height="35" fill="#8b5cf6" opacity="0.8"/>
#             <rect x="240" y="45" width="15" height="20" fill="#8b5cf6" opacity="0.8"/>
            
#             <!-- Labels -->
#             <text x="95" y="75" text-anchor="middle" font-size="8" fill="#64748b">VIV</text>
#             <text x="205" y="75" text-anchor="middle" font-size="8" fill="#64748b">Wave Motion</text>
#             <text x="20" y="40" text-anchor="middle" font-size="8" fill="#64748b" transform="rotate(-90 20 40)">Cycles</text>
#             <text x="160" y="75" text-anchor="middle" font-size="8" fill="#64748b">Δσ -></text>
#         </svg>
#         '''
    
#     def _get_fad_svg(self, result) -> str:
#         """Generate mini FAD diagram with assessment point."""
#         # Get current Kr, Lr
#         kr = getattr(result, 'final_Kr', 0.5) if result else 0.5
#         lr = getattr(result, 'final_Lr', 0.3) if result else 0.3
#         failure_mode = getattr(result, 'failure_mode', None) if result else None
        
#         # Convert to pixel coordinates (origin at bottom-left)
#         px = 40 + lr * 180  # Lr 0-1.2 maps to 40-260
#         py = 100 - kr * 80   # Kr 0-1.2 maps to 100-20
        
#         # Point color based on status
#         point_color = '#ef4444' if failure_mode and getattr(failure_mode, 'value', '') == 'FAD_EXCEEDED' else '#22c55e'
        
#         return f'''
#         <svg width="100%" height="120" viewBox="0 0 300 120" xmlns="http://www.w3.org/2000/svg">
#             <!-- Background -->
#             <rect width="300" height="120" fill="#f8fafc" rx="4"/>
            
#             <!-- Axes -->
#             <line x1="40" y1="100" x2="280" y2="100" stroke="#94a3b8" stroke-width="1"/>
#             <line x1="40" y1="100" x2="40" y2="15" stroke="#94a3b8" stroke-width="1"/>
            
#             <!-- FAD Curve (BS7910 Option 1) -->
#             <path d="M 40 100 
#                      Q 40 40, 100 30 
#                      T 200 25
#                      L 200 100 Z" 
#                   fill="#d1fae5" fill-opacity="0.5" stroke="#10b981" stroke-width="2"/>
            
#             <!-- Safe region label -->
#             <text x="100" y="70" font-size="10" fill="#10b981" font-weight="bold">SAFE</text>
            
#             <!-- Assessment point -->
#             <circle cx="{px}" cy="{py}" r="6" fill="{point_color}" stroke="white" stroke-width="2"/>
            
#             <!-- Dashed line to point -->
#             <line x1="40" y1="{py}" x2="{px}" y2="{py}" stroke="{point_color}" stroke-width="1" stroke-dasharray="3,2"/>
#             <line x1="{px}" y1="100" x2="{px}" y2="{py}" stroke="{point_color}" stroke-width="1" stroke-dasharray="3,2"/>
            
#             <!-- Axis labels -->
#             <text x="160" y="115" text-anchor="middle" font-size="10" fill="#64748b">L<tspan baseline-shift="sub" font-size="8">r</tspan></text>
#             <text x="15" y="60" text-anchor="middle" font-size="10" fill="#64748b" transform="rotate(-90 15 60)">K<tspan baseline-shift="sub" font-size="8">r</tspan></text>
            
#             <!-- Values at point -->
#             <text x="{px + 10}" y="{py - 5}" font-size="9" fill="{point_color}">({lr:.2f}, {kr:.2f})</text>
#         </svg>
#         '''
    
#     def update(self):
#         """Update pipeline with current state."""
#         if self._active_stage:
#             self._detail_container.clear()
#             self._show_stage_detail(self._active_stage)





# # app/screens/fatigue/single/components/results/calculation_pipeline.py
# """
# Calculation Pipeline Visualization - MATLAB EXACT PARITY

# Shows the actual fCrackGrow6 algorithm flow with correct formulas:
# 1. Load Histogram -> VIV + WM combined -> [Pm, Pb, N] array
# 2. Stress Intensity -> K = M·fw·kt·Mk·Mm·σ·√(πa) per BS7910 Annex M
# 3. Crack Growth -> Two-stage Paris law: da/dN = C·ΔK^m
# 4. FAD Assessment -> Kr = K/Kmat, Lr = σref·ksr/σy (STATIC design stresses)
# 5. Life Prediction -> Years until FAD exceeded or geometry limit

# MATLAB source: fCrackGrow6.m, evalFlawSize3.m, getCrackGrowthParam.m
# """

# from typing import Optional, Dict, Any, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState

# logger = logging.getLogger(__name__)


# class CalculationPipeline:
#     """Pipeline visualization matching MATLAB fCrackGrow6.m exactly."""
    
#     STAGES = [
#         {
#             'id': 'histogram',
#             'icon': 'bar_chart',
#             'title': 'Load Histogram',
#             'subtitle': 'VIV + Wave Motion',
#             'color': '#3b82f6',
#             'bg': '#dbeafe',
#         },
#         {
#             'id': 'sif',
#             'icon': 'bolt',
#             'title': 'Stress Intensity',
#             'subtitle': 'BS7910 Annex M',
#             'color': '#8b5cf6',
#             'bg': '#ede9fe',
#         },
#         {
#             'id': 'growth',
#             'icon': 'trending_up',
#             'title': 'Crack Growth',
#             'subtitle': 'Paris Law',
#             'color': '#f59e0b',
#             'bg': '#fef3c7',
#         },
#         {
#             'id': 'fad',
#             'icon': 'gps_fixed',
#             'title': 'FAD Assessment',
#             'subtitle': 'BS7910 Option 1',
#             'color': '#10b981',
#             'bg': '#d1fae5',
#         },
#         {
#             'id': 'life',
#             'icon': 'flag',
#             'title': 'Life Prediction',
#             'subtitle': 'Final Result',
#             'color': '#ef4444',
#             'bg': '#fee2e2',
#         },
#     ]
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._active_stage: Optional[str] = None
#         self._stage_buttons: Dict[str, ui.button] = {}
#         self._detail_container: Optional[ui.element] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the pipeline UI."""
#         ui.add_head_html('''
#         <style>
#             .pipeline-stage { transition: all 0.3s ease; }
#             .pipeline-stage:hover { transform: translateY(-2px); }
#             .pipeline-stage.active { transform: scale(1.05); box-shadow: 0 8px 25px -5px rgba(0,0,0,0.2); }
#             .formula-box { font-family: 'Cambria Math', 'Times New Roman', serif; }
#             .stage-detail-card { animation: slideIn 0.3s ease; }
#             @keyframes slideIn { from { opacity: 0; transform: translateY(-10px); } to { opacity: 1; transform: translateY(0); } }
#             .code-block { font-family: 'Consolas', 'Monaco', monospace; font-size: 12px; }
#         </style>
#         ''')
        
#         with ui.expansion(
#             'Calculation Pipeline',
#             icon='account_tree',
#             value=False
#         ).classes('w-full bg-slate-50') as self._expansion:
            
#             with ui.column().classes('w-full gap-4 p-4'):
#                 self._build_pipeline_row()
#                 self._detail_container = ui.column().classes('w-full')
#                 self._show_default_content()
    
#     def _build_pipeline_row(self):
#         """Build the horizontal pipeline."""
#         with ui.row().classes('w-full justify-center items-center gap-0 py-4'):
#             for i, stage in enumerate(self.STAGES):
#                 with ui.column().classes('items-center'):
#                     btn = ui.button(
#                         on_click=lambda s=stage['id']: self._on_stage_click(s)
#                     ).classes('pipeline-stage w-20 h-20 rounded-2xl shadow-lg').props('flat')
                    
#                     with btn:
#                         ui.icon(stage['icon']).classes('text-3xl')
                    
#                     btn.style(f"background-color: {stage['bg']}; color: {stage['color']};")
#                     self._stage_buttons[stage['id']] = btn
                    
#                     ui.label(stage['title']).classes('text-xs font-semibold text-slate-700 mt-2')
#                     ui.label(stage['subtitle']).classes('text-xs text-slate-400')
                
#                 if i < len(self.STAGES) - 1:
#                     with ui.column().classes('items-center mx-2'):
#                         ui.icon('arrow_forward').classes('text-slate-300')
    
#     def _on_stage_click(self, stage_id: str):
#         """Handle stage click."""
#         prev_active = self._active_stage
        
#         if self._active_stage == stage_id:
#             self._active_stage = None
#         else:
#             self._active_stage = stage_id
        
#         for sid, btn in self._stage_buttons.items():
#             stage = next(s for s in self.STAGES if s['id'] == sid)
#             if sid == self._active_stage:
#                 btn.style(f"background-color: {stage['color']}; color: white;")
#                 btn.classes(add='active')
#             else:
#                 btn.style(f"background-color: {stage['bg']}; color: {stage['color']};")
#                 btn.classes(remove='active')
        
#         self._detail_container.clear()
#         if self._active_stage:
#             self._show_stage_detail(self._active_stage)
#         else:
#             self._show_default_content()
    
#     def _show_default_content(self):
#         """Show default hint."""
#         with self._detail_container:
#             with ui.row().classes('w-full justify-center py-6'):
#                 ui.icon('touch_app').classes('text-4xl text-slate-300 mr-2')
#                 ui.label('Click any stage to see the MATLAB calculation details').classes('text-slate-400 italic')
    
#     def _show_stage_detail(self, stage_id: str):
#         """Show stage details."""
#         with self._detail_container:
#             if stage_id == 'histogram':
#                 self._render_histogram_stage()
#             elif stage_id == 'sif':
#                 self._render_sif_stage()
#             elif stage_id == 'growth':
#                 self._render_growth_stage()
#             elif stage_id == 'fad':
#                 self._render_fad_stage()
#             elif stage_id == 'life':
#                 self._render_life_stage()

#     # =======================================================================
#     # STAGE 1: HISTOGRAM
#     # =======================================================================
    
#     def _render_histogram_stage(self):
#         """Render histogram stage - MATLAB loadHistograms."""
#         stage = self.STAGES[0]
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Description
#                 with ui.column().classes('flex-grow gap-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('MATLAB: loadHistograms.m, reBinHist.m').classes('text-xs text-slate-400 font-mono')
                    
#                     # Process description
#                     with ui.card().classes('bg-blue-50 p-3'):
#                         ui.label('Input Processing').classes('font-semibold text-slate-700 text-sm')
#                         with ui.column().classes('gap-1 mt-2'):
#                             with ui.row().classes('gap-2 items-center'):
#                                 ui.html('<div class="w-3 h-3 bg-blue-500 rounded"></div>')
#                                 ui.label('VIV (Vortex-Induced Vibration) - from current flow').classes('text-sm')
#                             with ui.row().classes('gap-2 items-center'):
#                                 ui.html('<div class="w-3 h-3 bg-purple-500 rounded"></div>')
#                                 ui.label('WM (Wave Motion) - from surface waves').classes('text-sm')
#                             with ui.row().classes('gap-2 items-center'):
#                                 ui.html('<div class="w-3 h-3 bg-green-500 rounded"></div>')
#                                 ui.label('Combined -> 100 bins via reBinHist').classes('text-sm')
                    
#                     # Output format
#                     with ui.card().classes('bg-slate-100 p-3'):
#                         ui.label('Output: loadHisto array').classes('font-semibold text-slate-700 text-sm')
#                         ui.html('''
#                             <pre class="code-block text-slate-600 mt-2">
# loadHisto = [Pm, Pb, N]  % per bin
#   Pm = 2 × stress_amplitude  (MPa)
#   Pb = 0  (no bending from histogram)
#   N  = cycle_count</pre>
#                         ''')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Loaded Data').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     histogram = self._state.histogram
#                     session = self._state.session
                    
#                     cycles = f'{histogram.total_cycles:,.0f}' if histogram else '--'
#                     bins = str(histogram.num_bins) if histogram else '--'
#                     depth = f'{int(session.water_depth_ft):,} ft' if session and session.water_depth_ft else '--'
#                     zone = '--'
#                     if histogram and hasattr(histogram, 'zone'):
#                         z = histogram.zone
#                         zone = z.value if hasattr(z, 'value') else str(z)
                    
#                     self._value_row('Total Cycles/Year', cycles, icon='repeat')
#                     self._value_row('Histogram Bins', bins, icon='view_week')
#                     self._value_row('Water Depth', depth, icon='waves')
#                     self._value_row('Zone', zone, icon='location_on')

#     # =======================================================================
#     # STAGE 2: STRESS INTENSITY FACTOR
#     # =======================================================================
    
#     def _render_sif_stage(self):
#         """Render SIF stage - MATLAB evalFlawSize3.m."""
#         stage = self.STAGES[1]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formulas
#                 with ui.column().classes('flex-grow gap-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('MATLAB: evalFlawSize3.m, m732/m734/m736.m').classes('text-xs text-slate-400 font-mono')
                    
#                     # Main K formula
#                     with ui.card().classes('bg-purple-50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-lg text-slate-800 mb-2">
#                                 K = M · f<sub>w</sub> · k<sub>t</sub> · M<sub>k</sub> · M<sub>m</sub> · σ · √(πa)
#                             </div>
#                         ''')
                        
#                         with ui.row().classes('gap-4 flex-wrap text-xs'):
#                             self._formula_term('M', 'Bulging correction')
#                             self._formula_term('f<sub>w</sub>', 'Finite width')
#                             self._formula_term('k<sub>t</sub>', 'SCF (ktm, ktb)')
#                             self._formula_term('M<sub>k</sub>', 'Weld toe magnification')
#                             self._formula_term('M<sub>m</sub>', 'BS7910 Annex M factor')
                    
#                     # K90 and K0
#                     with ui.row().classes('gap-4'):
#                         with ui.card().classes('flex-1 bg-slate-100 p-3'):
#                             ui.label('K₉₀ (Deepest Point)').classes('font-semibold text-sm')
#                             ui.html('<pre class="code-block text-xs mt-1">Y_m90 = M·fw·ktm·Mkm90·Mm90\nY_b90 = M·fw·ktb·Mkb90·Mb90\nK90 = (Ym90·Pm + Yb90·Pb_eff)·√(πa)</pre>')
#                         with ui.card().classes('flex-1 bg-slate-100 p-3'):
#                             ui.label('K₀ (Surface Point)').classes('font-semibold text-sm')
#                             ui.html('<pre class="code-block text-xs mt-1">Y_m0 = M·fw·ktm·Mkm0·Mm0\nY_b0 = M·fw·ktb·Mkb0·Mb0\nK0 = (Ym0·Pm + Yb0·Pb_eff)·√(πa)</pre>')
                    
#                     # Effective bending
#                     with ui.row().classes('items-center gap-2 text-sm'):
#                         ui.icon('info').classes('text-purple-500')
#                         ui.html('<span class="text-slate-600">P<sub>b,eff</sub> = P<sub>b</sub> + (k<sub>m</sub> - 1)·P<sub>m</sub> where <b>k<sub>m</sub> = 1.1</b> (hardcoded misalignment)</span>')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Calculated Values').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     paris = result.paris_law if result and hasattr(result, 'paris_law') else None
                    
#                     dk_th = f'{paris.delta_K_th:.0f} MPa√mm' if paris else '--'
#                     dk_trans = f'{paris.delta_K_transition:.0f} MPa√mm' if paris and paris.delta_K_transition else '--'
                    
#                     self._value_row('Threshold ΔK_th', dk_th, icon='horizontal_rule')
#                     self._value_row('Transition ΔK_T', dk_trans, icon='swap_vert')
                    
#                     ui.separator().classes('my-2')
#                     ui.label('Units: MPa√mm throughout').classes('text-xs text-slate-400 italic')

#     # =======================================================================
#     # STAGE 3: CRACK GROWTH (PARIS LAW)
#     # =======================================================================
    
#     def _render_growth_stage(self):
#         """Render crack growth stage - MATLAB fCrackGrow6.m Paris law."""
#         stage = self.STAGES[2]
#         result = self._state.analysis
#         session = self._state.session
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formulas
#                 with ui.column().classes('flex-grow gap-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('MATLAB: fCrackGrow6.m, getCrackGrowthParam.m').classes('text-xs text-slate-400 font-mono')
                    
#                     # Two-stage Paris law
#                     with ui.card().classes('bg-amber-50 p-4'):
#                         ui.label('Two-Stage Paris Law (BS7910 Table 8.1)').classes('font-semibold text-slate-700 mb-2')
                        
#                         ui.html('''
#                             <pre class="code-block text-slate-700">
# if ΔK < ΔK_th:
#     da/dN = 0                    % No growth below threshold
    
# elif ΔK ≤ ΔK_transition:
#     da/dN = C₁ · ΔK^m₁           % Stage A (lower rate)
    
# else:
#     da/dN = C₂ · ΔK^m₂           % Stage B (higher rate)</pre>
#                         ''')
                    
#                     # Crack type specific growth
#                     with ui.card().classes('bg-slate-100 p-3'):
#                         ui.label('Growth Integration').classes('font-semibold text-sm text-slate-700')
#                         ui.html('''
#                             <pre class="code-block text-xs mt-2 text-slate-600">
# % Per histogram bin:
# dN = N / Increments × Blocks

# % Depth growth:
# if EMBEDDED:
#     a = a + 2·(da/dN)·dN    % Both crack tips
#     p = p - (da/dN)·dN      % Embedment decreases
# else:
#     a = a + (da/dN)·dN      % Single tip

# % Length growth (all types):
# 2c = 2c + 2·(dc/dN)·dN      % Both ends</pre>
#                         ''')
                
#                 # Right: Values
#                 with ui.card().classes('w-64 bg-slate-50'):
#                     ui.label('Crack Evolution').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     # Get crack dimensions
#                     initial_a, initial_2c = None, None
#                     if session:
#                         a_in = getattr(session, 'initial_crack_depth_in', None)
#                         c2_in = getattr(session, 'initial_crack_length_in', None)
#                         if a_in: initial_a = a_in * 25.4
#                         if c2_in: initial_2c = c2_in * 25.4
                    
#                     final_a = getattr(result, 'final_a_mm', None) if result else None
#                     final_2c = getattr(result, 'final_2c_mm', None) if result else None
#                     stable_a = getattr(result, 'stable_a_mm', None) if result else None
#                     stable_2c = getattr(result, 'stable_2c_mm', None) if result else None
                    
#                     # Initial
#                     ui.label('Initial').classes('text-xs text-slate-400')
#                     if initial_a and initial_2c:
#                         ui.label(f'a={initial_a:.2f}, 2c={initial_2c:.2f} mm').classes('font-mono text-sm')
#                     else:
#                         ui.label('--').classes('text-slate-400')
                    
#                     ui.icon('arrow_downward').classes('text-amber-500 my-2')
                    
#                     # Last stable
#                     ui.label('Last Stable').classes('text-xs text-slate-400')
#                     if stable_a and stable_2c:
#                         ui.label(f'a={stable_a:.2f}, 2c={stable_2c:.2f} mm').classes('font-mono text-sm text-green-700')
#                     else:
#                         ui.label('--').classes('text-slate-400')
                    
#                     ui.icon('arrow_downward').classes('text-red-500 my-1')
                    
#                     # At failure
#                     ui.label('At Failure').classes('text-xs text-slate-400')
#                     if final_a and final_2c:
#                         ui.label(f'a={final_a:.2f}, 2c={final_2c:.2f} mm').classes('font-mono text-sm text-red-700 font-bold')
#                         if initial_a and initial_a > 0:
#                             growth = ((final_a - initial_a) / initial_a) * 100
#                             ui.label(f'+{growth:.0f}% depth growth').classes('text-xs text-amber-600')
#                     else:
#                         ui.label('--').classes('text-slate-400')

#     # =======================================================================
#     # STAGE 4: FAD ASSESSMENT
#     # =======================================================================
    
#     def _render_fad_stage(self):
#         """Render FAD stage - MATLAB evalFlawSize3.m + kLimit.m."""
#         stage = self.STAGES[3]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Formulas
#                 with ui.column().classes('flex-grow gap-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('MATLAB: evalFlawSize3.m, kLimit.m, p102/p104/p106.m').classes('text-xs text-slate-400 font-mono')
                    
#                     # FAD coordinates
#                     with ui.card().classes('bg-green-50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-lg text-slate-800 mb-2">
#                                 K<sub>r</sub> = K<sub>max</sub> / K<sub>mat</sub>
#                                 &nbsp;&nbsp;&nbsp;&nbsp;
#                                 L<sub>r</sub> = σ<sub>ref</sub> · k<sub>sr</sub> / σ<sub>y</sub>
#                             </div>
#                         ''')
                        
#                         with ui.row().classes('gap-4 flex-wrap text-xs'):
#                             self._formula_term('K<sub>max</sub>', 'max(K₉₀, K₀)')
#                             self._formula_term('K<sub>mat</sub>', 'Fracture toughness')
#                             self._formula_term('σ<sub>ref</sub>', 'Reference stress (BS7910)')
#                             self._formula_term('k<sub>sr</sub>', 'SCF for ref stress')
                    
#                     # CRITICAL: Static design stresses
#                     with ui.card().classes('bg-red-50 p-3 border border-red-200'):
#                         ui.label('! CRITICAL: FAD Check Uses STATIC Design Stresses').classes('font-semibold text-red-700 text-sm')
#                         ui.html('''
#                             <pre class="code-block text-xs mt-2 text-slate-700">
# % NOT histogram Pm/Pb! (MATLAB UnstableFractureInputData.m)
# Pm0 = 0.8 × 555 = 444 MPa  (design membrane)
# Pb0 = 0 MPa                 (design bending)

# % evalFlawSize3.m returns:
# %   Kri, Lri = from histogram (for ΔK)
# %   Kr, Lr   = from Pm0, Pb0 (for FAD check) <- USED!</pre>
#                         ''')
                    
#                     # FAD curve mini diagram
#                     ui.html(self._get_fad_svg(result)).classes('w-full mt-2')
                
#                 # Right: Values
#                 with ui.card().classes('w-56 bg-slate-50'):
#                     ui.label('Assessment Point').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     kr = getattr(result, 'final_Kr', None) if result else None
#                     lr = getattr(result, 'final_Lr', None) if result else None
#                     failure_mode = getattr(result, 'failure_mode', None) if result else None
                    
#                     self._value_row('Final Kr', f'{kr:.4f}' if kr else '--', icon='radio_button_checked')
#                     self._value_row('Final Lr', f'{lr:.4f}' if lr else '--', icon='radio_button_checked')
                    
#                     ui.separator().classes('my-2')
                    
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         if fm_str == 'FAD_EXCEEDED':
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('cancel').classes('text-red-500 text-xl')
#                                 ui.label('Outside FAD -> Failure').classes('font-semibold text-red-600 text-sm')
#                         else:
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('check_circle').classes('text-green-500 text-xl')
#                                 ui.label('Inside FAD -> Safe').classes('font-semibold text-green-600 text-sm')

#     # =======================================================================
#     # STAGE 5: LIFE PREDICTION
#     # =======================================================================
    
#     def _render_life_stage(self):
#         """Render life prediction stage."""
#         stage = self.STAGES[4]
#         result = self._state.analysis
        
#         with ui.card().classes('w-full stage-detail-card').style(f'border-left: 4px solid {stage["color"]}'):
#             with ui.row().classes('w-full gap-6'):
#                 # Left: Algorithm
#                 with ui.column().classes('flex-grow gap-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon']).classes('text-3xl').style(f'color: {stage["color"]}')
#                         with ui.column().classes('gap-0'):
#                             ui.label(stage['title']).classes('text-xl font-bold text-slate-800')
#                             ui.label('MATLAB: fCrackGrow6.m main loop').classes('text-xs text-slate-400 font-mono')
                    
#                     # Main loop structure
#                     with ui.card().classes('bg-red-50 p-4'):
#                         ui.label('Main Loop Structure').classes('font-semibold text-slate-700 mb-2')
#                         ui.html('''
#                             <pre class="code-block text-xs text-slate-700">
# while stable:
#     if years < max_years (60):
#         for increment in n_increments:
#             for bin in histogram_bins:
#                 1. Check STATIC FAD (Pm0, Pb0)
#                 2. Check geometry limits
#                 3. Calculate K90, K0
#                 4. Calculate da/dN (Paris)
#                 5. Grow crack
#                 6. Update cycles
    
#     nHistLoops++
#     if nHistLoops × Blocks > 5000: STOP</pre>
#                         ''')
                    
#                     # Termination criteria
#                     with ui.card().classes('bg-slate-100 p-3'):
#                         ui.label('Termination Criteria').classes('font-semibold text-slate-700 text-sm mb-2')
                        
#                         criteria = [
#                             ('gps_fixed', 'FAD_EXCEEDED', 'Kr, Lr outside FAD curve (inpolygon check)', '#ef4444'),
#                             ('crop_square', 'GEOMETRY_LIMIT', 'checkCrackDimLimits.m returns false', '#f59e0b'),
#                             ('schedule', 'MAX_YEARS', 'accumLife ≥ 60 years (stable)', '#22c55e'),
#                         ]
                        
#                         for icon, code, desc, color in criteria:
#                             with ui.row().classes('items-start gap-2 mb-1'):
#                                 ui.icon(icon).classes('text-sm').style(f'color: {color}')
#                                 with ui.column().classes('gap-0'):
#                                     ui.label(code).classes('font-mono text-xs font-bold').style(f'color: {color}')
#                                     ui.label(desc).classes('text-xs text-slate-500')
                
#                 # Right: Result
#                 with ui.card().classes('w-64 bg-slate-50'):
#                     ui.label('Final Result').classes('text-xs font-semibold text-slate-500 uppercase tracking-wide')
#                     ui.separator().classes('my-2')
                    
#                     life = getattr(result, 'remaining_life_years', None) if result else None
#                     failure_mode = getattr(result, 'failure_mode', None) if result else None
#                     a_over_B = getattr(result, 'a_over_B', None) if result else None
#                     loops = getattr(result, 'histogram_loops', None) if result else None
                    
#                     # Life - big display
#                     with ui.column().classes('items-center py-3'):
#                         if life is not None:
#                             ui.label(f'{life:.1f}').classes('text-5xl font-bold text-red-500')
#                             ui.label('years').classes('text-sm text-slate-500')
#                         else:
#                             ui.label('--').classes('text-4xl text-slate-300')
                    
#                     ui.separator().classes('my-2')
                    
#                     # Failure mode
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         fm_colors = {
#                             'FAD_EXCEEDED': '#ef4444',
#                             'GEOMETRY_LIMIT': '#f59e0b', 
#                             'MAX_YEARS': '#22c55e',
#                             'STABLE': '#22c55e',
#                         }
#                         color = fm_colors.get(fm_str, '#64748b')
                        
#                         with ui.row().classes('items-center gap-2'):
#                             ui.html(f'<div style="width:10px;height:10px;border-radius:50%;background:{color}"></div>')
#                             ui.label(fm_str).classes('font-mono text-sm font-bold').style(f'color: {color}')
                    
#                     if a_over_B is not None:
#                         self._value_row('Final a/B', f'{a_over_B:.4f}', icon='straighten')
#                     if loops is not None:
#                         self._value_row('Histogram Loops', str(loops), icon='loop')

#     # =======================================================================
#     # HELPERS
#     # =======================================================================
    
#     def _value_row(self, label: str, value: str, icon: str = None):
#         """Create a label-value row."""
#         with ui.row().classes('w-full justify-between items-center py-1'):
#             with ui.row().classes('items-center gap-2'):
#                 if icon:
#                     ui.icon(icon).classes('text-sm text-slate-400')
#                 ui.label(label).classes('text-sm text-slate-600')
#             ui.label(value).classes('text-sm font-semibold text-slate-800')
    
#     def _formula_term(self, symbol: str, desc: str):
#         """Create a formula term."""
#         with ui.column().classes('gap-0'):
#             ui.html(f'<span class="font-mono text-slate-800 font-semibold">{symbol}</span>').classes('text-xs')
#             ui.label(desc).classes('text-xs text-slate-500')
    
#     def _get_fad_svg(self, result) -> str:
#         """Generate mini FAD diagram."""
#         kr = getattr(result, 'final_Kr', 0.5) if result else 0.5
#         lr = getattr(result, 'final_Lr', 0.3) if result else 0.3
#         failure_mode = getattr(result, 'failure_mode', None) if result else None
        
#         px = 40 + min(lr, 1.2) * 150
#         py = 100 - min(kr, 1.2) * 70
        
#         point_color = '#ef4444' if failure_mode and getattr(failure_mode, 'value', '') == 'FAD_EXCEEDED' else '#22c55e'
        
#         return f'''
#         <svg width="100%" height="120" viewBox="0 0 280 120" xmlns="http://www.w3.org/2000/svg">
#             <rect width="280" height="120" fill="#f8fafc" rx="4"/>
            
#             <!-- Axes -->
#             <line x1="40" y1="100" x2="250" y2="100" stroke="#94a3b8" stroke-width="1"/>
#             <line x1="40" y1="100" x2="40" y2="15" stroke="#94a3b8" stroke-width="1"/>
            
#             <!-- FAD Curve (Option 1 approximate) -->
#             <path d="M 40 100 Q 40 35, 120 28 T 220 30 L 220 100 Z" 
#                   fill="#d1fae5" fill-opacity="0.5" stroke="#10b981" stroke-width="2"/>
            
#             <!-- Lr_max line -->
#             <line x1="220" y1="100" x2="220" y2="15" stroke="#ef4444" stroke-width="1" stroke-dasharray="4,2"/>
#             <text x="225" y="60" font-size="8" fill="#ef4444">Lr_max</text>
            
#             <!-- Safe region label -->
#             <text x="100" y="70" font-size="10" fill="#10b981" font-weight="bold">SAFE</text>
            
#             <!-- Assessment point -->
#             <circle cx="{px}" cy="{py}" r="6" fill="{point_color}" stroke="white" stroke-width="2"/>
            
#             <!-- Axis labels -->
#             <text x="145" y="115" text-anchor="middle" font-size="10" fill="#64748b">Lr</text>
#             <text x="15" y="60" text-anchor="middle" font-size="10" fill="#64748b" transform="rotate(-90 15 60)">Kr</text>
            
#             <!-- Point coordinates -->
#             <text x="{px + 8}" y="{py - 8}" font-size="8" fill="{point_color}">({lr:.2f}, {kr:.2f})</text>
#         </svg>
#         '''
    
#     def update(self):
#         """Update pipeline with current state."""
#         if self._active_stage:
#             self._detail_container.clear()
#             self._show_stage_detail(self._active_stage)














# """
# Calculation Pipeline Visualization Component.

# Rich, interactive visualization showing the fracture mechanics calculation
# flow with visual diagrams, formulas, and input-adaptive content.
# """

# from typing import Optional, Dict, Any, TYPE_CHECKING
# from nicegui import ui
# import logging

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState

# logger = logging.getLogger(__name__)


# class CalculationPipeline:
#     """Interactive pipeline visualization with rich visual content."""
    
#     # Stage definitions
#     STAGES = [
#         {
#             'id': 'histogram',
#             'icon': 'bar_chart',
#             'title': 'Fatigue Loading',
#             'subtitle': 'Stress Histogram',
#             'color': '#3b82f6',
#             'bg': '#dbeafe',
#         },
#         {
#             'id': 'sif',
#             'icon': 'ssid_chart',
#             'title': 'Stress Intensity',
#             'subtitle': 'K Calculation',
#             'color': '#8b5cf6',
#             'bg': '#ede9fe',
#         },
#         {
#             'id': 'fad',
#             'icon': 'gps_fixed',
#             'title': 'FAD Assessment',
#             'subtitle': 'Stability Check',
#             'color': '#10b981',
#             'bg': '#d1fae5',
#         },
#         {
#             'id': 'growth',
#             'icon': 'trending_up',
#             'title': 'Crack Growth',
#             'subtitle': 'Paris Law',
#             'color': '#f59e0b',
#             'bg': '#fef3c7',
#         },
#         {
#             'id': 'life',
#             'icon': 'flag',
#             'title': 'Life Prediction',
#             'subtitle': 'Final Result',
#             'color': '#ef4444',
#             'bg': '#fee2e2',
#         },
#     ]
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._active_stage: Optional[str] = None
#         self._stage_buttons: Dict[str, ui.button] = {}
#         self._detail_container: Optional[ui.element] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the pipeline UI."""
#         # Add custom styles
#         ui.add_head_html('''
#         <style>
#             .pipeline-stage {
#                 transition: all 0.3s ease;
#                 cursor: pointer;
#             }
#             .pipeline-stage:hover {
#                 transform: translateY(-3px);
#                 box-shadow: 0 8px 25px -5px rgba(0,0,0,0.3);
#             }
#             .pipeline-stage.active {
#                 transform: scale(1.08);
#                 box-shadow: 0 10px 30px -5px rgba(0,0,0,0.4);
#             }
#             .pipeline-connector {
#                 background: linear-gradient(90deg, #475569 0%, #64748b 50%, #475569 100%);
#                 background-size: 200% 100%;
#                 animation: shimmer 3s infinite;
#             }
#             @keyframes shimmer {
#                 0% { background-position: 200% 0; }
#                 100% { background-position: -200% 0; }
#             }
#             .formula-box {
#                 font-family: 'Cambria Math', 'Latin Modern Math', 'STIX Two Math', Georgia, serif;
#                 letter-spacing: 0.5px;
#             }
#             .stage-detail-card {
#                 animation: slideIn 0.3s ease;
#             }
#             @keyframes slideIn {
#                 from { opacity: 0; transform: translateY(-10px); }
#                 to { opacity: 1; transform: translateY(0); }
#             }
#             .value-pill {
#                 background: rgba(255,255,255,0.1);
#                 border: 1px solid rgba(255,255,255,0.2);
#                 border-radius: 6px;
#                 padding: 4px 10px;
#             }
#         </style>
#         ''')
        
#         with ui.expansion(
#             'Calculation Pipeline',
#             icon='account_tree',
#             value=False
#         ).classes('w-full') as self._expansion:
            
#             with ui.column().classes('w-full gap-4 p-4'):
#                 # Hint text
#                 with ui.row().classes('w-full items-center gap-2 mb-2'):
#                     ui.icon('touch_app', size='sm').classes('text-blue-400')
#                     ui.label('Click any stage to explore the calculation methodology').classes('text-slate-400 text-sm')
                
#                 # Pipeline stages row
#                 self._build_pipeline_row()
                
#                 # Detail container
#                 self._detail_container = ui.column().classes('w-full')
    
#     def _build_pipeline_row(self):
#         """Build the horizontal pipeline with stages."""
#         with ui.row().classes('w-full justify-center items-center gap-0 py-4'):
#             for i, stage in enumerate(self.STAGES):
#                 # Stage button
#                 with ui.column().classes('items-center'):
#                     btn = ui.button(
#                         on_click=lambda s=stage['id']: self._on_stage_click(s)
#                     ).classes(
#                         'pipeline-stage w-20 h-20 rounded-2xl shadow-lg'
#                     ).props('flat unelevated')
                    
#                     with btn:
#                         ui.icon(stage['icon']).classes('text-2xl')
                    
#                     btn.style(f'''
#                         background-color: {stage['bg']};
#                         color: {stage['color']};
#                     ''')
                    
#                     self._stage_buttons[stage['id']] = btn
                    
#                     # Labels
#                     ui.label(stage['title']).classes('text-xs font-semibold text-slate-300 mt-2')
#                     ui.label(stage['subtitle']).classes('text-xs text-slate-500')
                
#                 # Connector
#                 if i < len(self.STAGES) - 1:
#                     with ui.column().classes('items-center mx-1'):
#                         ui.element('div').classes('pipeline-connector w-8 h-1 rounded-full')
    
#     def _on_stage_click(self, stage_id: str):
#         """Handle stage click."""
#         prev_active = self._active_stage
        
#         if self._active_stage == stage_id:
#             self._active_stage = None
#         else:
#             self._active_stage = stage_id
        
#         # Update button styles
#         for sid, btn in self._stage_buttons.items():
#             stage = next(s for s in self.STAGES if s['id'] == sid)
#             if sid == self._active_stage:
#                 btn.style(f'''
#                     background-color: {stage['color']};
#                     color: white;
#                 ''')
#                 btn.classes(add='active')
#             else:
#                 btn.style(f'''
#                     background-color: {stage['bg']};
#                     color: {stage['color']};
#                 ''')
#                 btn.classes(remove='active')
        
#         # Update content
#         self._detail_container.clear()
#         if self._active_stage:
#             self._show_stage_detail(self._active_stage)
    
#     def _show_stage_detail(self, stage_id: str):
#         """Show detailed content for a stage."""
#         with self._detail_container:
#             if stage_id == 'histogram':
#                 self._render_histogram_stage()
#             elif stage_id == 'sif':
#                 self._render_sif_stage()
#             elif stage_id == 'fad':
#                 self._render_fad_stage()
#             elif stage_id == 'growth':
#                 self._render_growth_stage()
#             elif stage_id == 'life':
#                 self._render_life_stage()
    
#     # ===========================================================================
#     # STAGE 1: FATIGUE LOADING
#     # ===========================================================================
    
#     def _render_histogram_stage(self):
#         """Render histogram stage details."""
#         stage = self.STAGES[0]
#         color = stage['color']
        
#         with ui.card().classes('w-full stage-detail-card bg-slate-800/50').style(f'border-left: 4px solid {color}'):
#             with ui.row().classes('w-full gap-6 p-4'):
#                 # Left: Visuals + Description
#                 with ui.column().classes('flex-1 gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon'], size='md').style(f'color: {color}')
#                         ui.label(stage['title']).classes('text-xl font-bold text-white')
                    
#                     ui.label(
#                         'The analysis combines operational fatigue data from two sources into a unified stress histogram.'
#                     ).classes('text-slate-300 text-sm')
                    
#                     # Visual: Histogram combination diagram
#                     ui.html(self._get_histogram_svg()).classes('w-full')
                    
#                     # Two sources explanation
#                     with ui.row().classes('gap-6 mt-2'):
#                         with ui.card().classes('flex-1 bg-blue-900/30 p-3'):
#                             with ui.row().classes('items-center gap-2 mb-2'):
#                                 ui.element('div').classes('w-3 h-3 rounded-full bg-blue-500')
#                                 ui.label('VIV Loading').classes('font-semibold text-blue-300')
#                             ui.label('Vortex-Induced Vibration from ocean currents causing cyclic bending').classes('text-xs text-slate-400')
                        
#                         with ui.card().classes('flex-1 bg-purple-900/30 p-3'):
#                             with ui.row().classes('items-center gap-2 mb-2'):
#                                 ui.element('div').classes('w-3 h-3 rounded-full bg-purple-500')
#                                 ui.label('Wave Motion').classes('font-semibold text-purple-300')
#                             ui.label('Surface wave loading transmitted down the riser structure').classes('text-xs text-slate-400')
                    
#                     # Formula
#                     with ui.card().classes('bg-slate-700/50 p-3 mt-2'):
#                         ui.html('''
#                             <div class="formula-box text-lg text-white">
#                                 P<sub>m</sub> = 2 × σ<sub>amplitude</sub>
#                             </div>
#                             <div class="text-slate-400 text-xs mt-1">
#                                 Each bin converts stress amplitude to full stress range for fatigue calculation
#                             </div>
#                         ''')
                
#                 # Right: Values panel
#                 with ui.card().classes('w-52 bg-slate-700/30 p-4'):
#                     ui.label('Input Parameters').classes('text-xs font-semibold text-slate-400 uppercase tracking-wide mb-3')
                    
#                     histogram = getattr(self._state, 'histogram', None)
#                     session = getattr(self._state, 'session', None)
                    
#                     # Values
#                     cycles = '--'
#                     if histogram and hasattr(histogram, 'total_cycles'):
#                         cycles = f'{histogram.total_cycles:,.0f}'
#                     self._value_row('Cycles/Year', cycles, 'repeat', color)
                    
#                     bins = '--'
#                     if histogram and hasattr(histogram, 'num_bins'):
#                         bins = str(histogram.num_bins)
#                     self._value_row('Stress Bins', bins, 'view_week', color)
                    
#                     depth = '--'
#                     if session and hasattr(session, 'water_depth_ft') and session.water_depth_ft:
#                         depth = f'{int(session.water_depth_ft):,} ft'
#                     self._value_row('Water Depth', depth, 'waves', color)
                    
#                     zone = '--'
#                     if histogram and hasattr(histogram, 'zone'):
#                         z = histogram.zone
#                         zone = z.value if hasattr(z, 'value') else str(z)
#                     self._value_row('Fatigue Zone', zone, 'location_on', color)
    
#     # ===========================================================================
#     # STAGE 2: STRESS INTENSITY FACTOR
#     # ===========================================================================
    
#     def _render_sif_stage(self):
#         """Render stress intensity factor stage."""
#         stage = self.STAGES[1]
#         color = stage['color']
        
#         # Get crack location for adaptive content
#         crack_loc = self._get_crack_location()
        
#         with ui.card().classes('w-full stage-detail-card bg-slate-800/50').style(f'border-left: 4px solid {color}'):
#             with ui.row().classes('w-full gap-6 p-4'):
#                 # Left: Visuals + Description
#                 with ui.column().classes('flex-1 gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon'], size='md').style(f'color: {color}')
#                         ui.label(stage['title']).classes('text-xl font-bold text-white')
                    
#                     ui.label(
#                         'The stress intensity factor K characterizes the stress field at the crack tip, '
#                         'determining whether the crack will grow under the applied loading.'
#                     ).classes('text-slate-300 text-sm')
                    
#                     # Crack geometry diagram (adaptive)
#                     ui.html(self._get_crack_geometry_svg(crack_loc)).classes('w-full')
                    
#                     # Main formula
#                     with ui.card().classes('bg-slate-700/50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-xl text-white mb-3">
#                                 K = M · f<sub>w</sub> · k<sub>t</sub> · M<sub>k</sub> · M<sub>m</sub> · σ · √(πa)
#                             </div>
#                         ''')
                        
#                         # Terms in grid
#                         with ui.row().classes('gap-4 flex-wrap'):
#                             self._formula_term('M', 'Bulging', 'Pressure bulge correction')
#                             self._formula_term('f<sub>w</sub>', 'Finite Width', 'Edge proximity effect')
#                             self._formula_term('k<sub>t</sub>', 'SCF', 'Stress concentration')
#                             self._formula_term('M<sub>k</sub>', 'Weld Toe', 'Local weld geometry')
#                             self._formula_term('M<sub>m</sub>', 'Geometry', 'Crack shape factor')
                    
#                     # Crack-location-specific note
#                     self._render_crack_location_note(crack_loc, color)
                
#                 # Right: Values panel
#                 with ui.card().classes('w-52 bg-slate-700/30 p-4'):
#                     ui.label('Crack Geometry').classes('text-xs font-semibold text-slate-400 uppercase tracking-wide mb-3')
                    
#                     session = getattr(self._state, 'session', None)
                    
#                     # Initial crack dimensions
#                     a_init = '--'
#                     c2_init = '--'
#                     if session:
#                         a_in = getattr(session, 'initial_crack_depth_in', None)
#                         c2_in = getattr(session, 'initial_crack_length_in', None)
#                         if a_in:
#                             a_init = f'{a_in * 25.4:.2f} mm'
#                         if c2_in:
#                             c2_init = f'{c2_in * 25.4:.2f} mm'
                    
#                     self._value_row('Initial a', a_init, 'height', color)
#                     self._value_row('Initial 2c', c2_init, 'swap_horiz', color)
                    
#                     # Wall thickness
#                     wt = '--'
#                     if session and hasattr(session, 'wall_thickness_in') and session.wall_thickness_in:
#                         wt = f'{session.wall_thickness_in * 25.4:.1f} mm'
#                     self._value_row('Wall (B)', wt, 'straighten', color)
                    
#                     # Crack type
#                     loc_display = self._get_crack_location_display(crack_loc)
#                     self._value_row('Location', loc_display, 'my_location', color)
    
#     # ===========================================================================
#     # STAGE 3: FAD ASSESSMENT
#     # ===========================================================================
    
#     def _render_fad_stage(self):
#         """Render FAD assessment stage."""
#         stage = self.STAGES[2]
#         color = stage['color']
        
#         result = getattr(self._state, 'analysis', None)
#         kr = getattr(result, 'final_Kr', None) if result else None
#         lr = getattr(result, 'final_Lr', None) if result else None
#         failure_mode = getattr(result, 'failure_mode', None) if result else None
        
#         with ui.card().classes('w-full stage-detail-card bg-slate-800/50').style(f'border-left: 4px solid {color}'):
#             with ui.row().classes('w-full gap-6 p-4'):
#                 # Left: Visuals + Description
#                 with ui.column().classes('flex-1 gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon'], size='md').style(f'color: {color}')
#                         ui.label(stage['title']).classes('text-xl font-bold text-white')
                    
#                     ui.label(
#                         'The Failure Assessment Diagram evaluates structural integrity against two failure modes: '
#                         'brittle fracture (K_r) and plastic collapse (L_r). Points inside the curve are safe.'
#                     ).classes('text-slate-300 text-sm')
                    
#                     # FAD Diagram with point
#                     ui.html(self._get_fad_svg(kr, lr, failure_mode)).classes('w-full')
                    
#                     # Two coordinate formulas
#                     with ui.row().classes('gap-4 mt-2'):
#                         with ui.card().classes('flex-1 bg-slate-700/50 p-3'):
#                             ui.html('''
#                                 <div class="formula-box text-lg text-white">K<sub>r</sub> = K<sub>max</sub> / K<sub>mat</sub></div>
#                             ''')
#                             ui.label('Fracture ratio: applied vs. material toughness').classes('text-xs text-slate-400 mt-1')
                        
#                         with ui.card().classes('flex-1 bg-slate-700/50 p-3'):
#                             ui.html('''
#                                 <div class="formula-box text-lg text-white">L<sub>r</sub> = σ<sub>ref</sub> / σ<sub>y</sub></div>
#                             ''')
#                             ui.label('Load ratio: reference stress vs. yield strength').classes('text-xs text-slate-400 mt-1')
                    
#                     # Important note about static check
#                     with ui.card().classes('bg-green-900/20 border border-green-700/30 p-3 mt-2'):
#                         with ui.row().classes('items-start gap-2'):
#                             ui.icon('info', size='sm').classes('text-green-400 mt-0.5')
#                             with ui.column().classes('gap-1'):
#                                 ui.label('Design Load Assessment').classes('text-green-300 font-semibold text-sm')
#                                 ui.label(
#                                     'FAD check uses static design stresses (P_m0 = 444 MPa) to ensure the structure '
#                                     'can survive maximum expected loads at each crack size.'
#                                 ).classes('text-slate-400 text-xs')
                
#                 # Right: Values panel
#                 with ui.card().classes('w-52 bg-slate-700/30 p-4'):
#                     ui.label('Assessment Point').classes('text-xs font-semibold text-slate-400 uppercase tracking-wide mb-3')
                    
#                     kr_str = f'{kr:.4f}' if kr is not None else '--'
#                     lr_str = f'{lr:.4f}' if lr is not None else '--'
                    
#                     self._value_row('K_r', kr_str, 'radio_button_checked', color)
#                     self._value_row('L_r', lr_str, 'radio_button_checked', color)
                    
#                     # Material toughness
#                     kmat = '--'
#                     if result and hasattr(result, 'kmat_mpa_sqrt_m'):
#                         kmat = f'{result.kmat_mpa_sqrt_m:.0f} MPa√m'
#                     self._value_row('K_mat', kmat, 'diamond', color)
                    
#                     # Status
#                     ui.separator().classes('my-3 bg-slate-600')
#                     if failure_mode:
#                         fm_str = failure_mode.value if hasattr(failure_mode, 'value') else str(failure_mode)
#                         if 'FAD' in fm_str:
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('cancel', size='sm').classes('text-red-400')
#                                 ui.label('Outside FAD').classes('text-red-400 font-semibold text-sm')
#                         else:
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('check_circle', size='sm').classes('text-green-400')
#                                 ui.label('Inside FAD').classes('text-green-400 font-semibold text-sm')
#                     else:
#                         ui.label('Run analysis to see status').classes('text-slate-500 text-xs italic')
    
#     # ===========================================================================
#     # STAGE 4: CRACK GROWTH
#     # ===========================================================================
    
#     def _render_growth_stage(self):
#         """Render crack growth stage."""
#         stage = self.STAGES[3]
#         color = stage['color']
        
#         result = getattr(self._state, 'analysis', None)
#         session = getattr(self._state, 'session', None)
        
#         # Get environment for adaptive content
#         env = self._get_environment()
        
#         with ui.card().classes('w-full stage-detail-card bg-slate-800/50').style(f'border-left: 4px solid {color}'):
#             with ui.row().classes('w-full gap-6 p-4'):
#                 # Left: Visuals + Description
#                 with ui.column().classes('flex-1 gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon'], size='md').style(f'color: {color}')
#                         ui.label(stage['title']).classes('text-xl font-bold text-white')
                    
#                     ui.label(
#                         'Cracks grow incrementally under cyclic loading. The Paris Law relates '
#                         'the growth rate to the stress intensity range at the crack tip.'
#                     ).classes('text-slate-300 text-sm')
                    
#                     # Paris Law curve diagram
#                     ui.html(self._get_paris_law_svg()).classes('w-full')
                    
#                     # Main formula
#                     with ui.card().classes('bg-slate-700/50 p-4'):
#                         ui.html('''
#                             <div class="formula-box text-xl text-white mb-2">
#                                 da/dN = C · ΔK<sup>m</sup>
#                             </div>
#                         ''')
                        
#                         with ui.row().classes('gap-6'):
#                             self._formula_term('da/dN', 'Growth Rate', 'mm per cycle')
#                             self._formula_term('C, m', 'Paris Constants', 'Environment dependent')
#                             self._formula_term('ΔK', 'SIF Range', 'Cyclic stress intensity')
                    
#                     # Two-stage explanation (visual, not code)
#                     with ui.row().classes('gap-4 mt-2'):
#                         with ui.card().classes('flex-1 bg-amber-900/20 border border-amber-700/30 p-3'):
#                             ui.label('Stage 1: ΔK < ΔK_transition').classes('text-amber-300 font-semibold text-sm')
#                             ui.label('Lower growth rate region with higher exponent m₁').classes('text-xs text-slate-400 mt-1')
                        
#                         with ui.card().classes('flex-1 bg-orange-900/20 border border-orange-700/30 p-3'):
#                             ui.label('Stage 2: ΔK ≥ ΔK_transition').classes('text-orange-300 font-semibold text-sm')
#                             ui.label('Higher growth rate region with lower exponent m₂').classes('text-xs text-slate-400 mt-1')
                    
#                     # Environment note
#                     self._render_environment_note(env, color)
                
#                 # Right: Values panel
#                 with ui.card().classes('w-56 bg-slate-700/30 p-4'):
#                     ui.label('Crack Evolution').classes('text-xs font-semibold text-slate-400 uppercase tracking-wide mb-3')
                    
#                     # Get dimensions
#                     initial_a = None
#                     initial_2c = None
#                     if session:
#                         a_in = getattr(session, 'initial_crack_depth_in', None)
#                         c2_in = getattr(session, 'initial_crack_length_in', None)
#                         if a_in:
#                             initial_a = a_in * 25.4
#                         if c2_in:
#                             initial_2c = c2_in * 25.4
                    
#                     final_a = getattr(result, 'final_a_mm', None) if result else None
#                     final_2c = getattr(result, 'final_2c_mm', None) if result else None
                    
#                     # Initial state
#                     ui.label('Initial').classes('text-slate-500 text-xs')
#                     if initial_a and initial_2c:
#                         with ui.row().classes('gap-2 mb-2'):
#                             ui.label(f'a={initial_a:.2f}').classes('value-pill text-xs text-slate-300')
#                             ui.label(f'2c={initial_2c:.2f}').classes('value-pill text-xs text-slate-300')
#                     else:
#                         ui.label('--').classes('text-slate-500')
                    
#                     # Arrow
#                     ui.icon('south', size='sm').classes('text-amber-500 my-2')
                    
#                     # Final state
#                     ui.label('Final').classes('text-slate-500 text-xs')
#                     if final_a and final_2c:
#                         with ui.row().classes('gap-2'):
#                             ui.label(f'a={final_a:.2f}').classes('value-pill text-xs text-amber-300 font-semibold')
#                             ui.label(f'2c={final_2c:.2f}').classes('value-pill text-xs text-amber-300 font-semibold')
                        
#                         # Growth percentage
#                         if initial_a and initial_a > 0:
#                             growth_pct = ((final_a - initial_a) / initial_a) * 100
#                             ui.separator().classes('my-3 bg-slate-600')
#                             with ui.row().classes('items-center justify-center gap-2'):
#                                 ui.icon('trending_up', size='sm').classes('text-amber-500')
#                                 ui.label(f'+{growth_pct:.0f}% depth growth').classes('text-amber-400 text-sm font-semibold')
#                     else:
#                         ui.label('Run analysis').classes('text-slate-500 text-xs italic')
    
#     # ===========================================================================
#     # STAGE 5: LIFE PREDICTION
#     # ===========================================================================
    
#     def _render_life_stage(self):
#         """Render life prediction stage."""
#         stage = self.STAGES[4]
#         color = stage['color']
        
#         result = getattr(self._state, 'analysis', None)
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         failure_mode = getattr(result, 'failure_mode', None) if result else None
#         a_over_B = getattr(result, 'a_over_B', None) if result else None
        
#         with ui.card().classes('w-full stage-detail-card bg-slate-800/50').style(f'border-left: 4px solid {color}'):
#             with ui.row().classes('w-full gap-6 p-4'):
#                 # Left: Visuals + Description
#                 with ui.column().classes('flex-1 gap-4'):
#                     # Header
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon(stage['icon'], size='md').style(f'color: {color}')
#                         ui.label(stage['title']).classes('text-xl font-bold text-white')
                    
#                     ui.label(
#                         'The analysis iterates through the fatigue histogram year by year, growing the crack '
#                         'until a termination criterion is reached.'
#                     ).classes('text-slate-300 text-sm')
                    
#                     # Timeline visualization
#                     ui.html(self._get_timeline_svg(life, failure_mode)).classes('w-full')
                    
#                     # Termination criteria (visual cards, not code)
#                     ui.label('Termination Criteria').classes('text-slate-400 text-sm font-semibold mt-2')
                    
#                     fm_str = failure_mode.value if failure_mode and hasattr(failure_mode, 'value') else str(failure_mode) if failure_mode else ''
                    
#                     with ui.row().classes('gap-3 flex-wrap'):
#                         self._criteria_card('FAD Exceeded', 'Assessment point exits safe region', 
#                                           'gps_fixed', '#ef4444', 'FAD' in fm_str)
#                         self._criteria_card('Geometry Limit', 'Crack exceeds validity bounds',
#                                           'crop_square', '#64748b', 'GEOMETRY' in fm_str)
#                         self._criteria_card('Max Years', 'Reached 60 years (stable)',
#                                           'schedule', '#22c55e', 'MAX' in fm_str or 'STABLE' in fm_str)
                
#                 # Right: Results panel
#                 with ui.card().classes('w-56 bg-slate-700/30 p-4'):
#                     ui.label('Final Result').classes('text-xs font-semibold text-slate-400 uppercase tracking-wide mb-3')
                    
#                     # Big life number
#                     with ui.column().classes('items-center py-4'):
#                         if life is not None:
#                             ui.label(f'{life:.1f}').classes('text-5xl font-bold').style(f'color: {color}')
#                             ui.label('years').classes('text-slate-400 text-sm')
#                         else:
#                             ui.icon('hourglass_empty', size='xl').classes('text-slate-600')
#                             ui.label('Pending').classes('text-slate-500 text-sm mt-2')
                    
#                     if failure_mode:
#                         ui.separator().classes('my-3 bg-slate-600')
                        
#                         # Failure mode display
#                         fm_display = {
#                             'FAD_EXCEEDED': ('FAD Exceeded', '#ef4444'),
#                             'CRACK_THROUGH': ('Through-Wall', '#f59e0b'),
#                             'STABLE': ('Stable', '#22c55e'),
#                             'MAX_YEARS': ('Max Years', '#22c55e'),
#                             'GEOMETRY_LIMIT': ('Geometry Limit', '#64748b'),
#                         }.get(fm_str, (fm_str, '#64748b'))
                        
#                         with ui.row().classes('items-center justify-center gap-2'):
#                             ui.element('div').classes('w-2 h-2 rounded-full').style(f'background: {fm_display[1]}')
#                             ui.label(fm_display[0]).classes('font-semibold text-sm').style(f'color: {fm_display[1]}')
                        
#                         # a/B ratio
#                         if a_over_B is not None:
#                             ui.separator().classes('my-3 bg-slate-600')
#                             self._value_row('Final a/B', f'{a_over_B * 100:.1f}%', 'straighten', color)
    
#     # ===========================================================================
#     # HELPER METHODS
#     # ===========================================================================
    
#     def _value_row(self, label: str, value: str, icon: str, color: str):
#         """Create a label-value row."""
#         with ui.row().classes('w-full justify-between items-center py-1'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon(icon, size='xs').classes('text-slate-500')
#                 ui.label(label).classes('text-xs text-slate-400')
#             ui.label(value).classes('text-sm font-semibold text-slate-200')
    
#     def _formula_term(self, symbol: str, name: str, desc: str):
#         """Create a formula term explanation."""
#         with ui.column().classes('gap-0'):
#             ui.html(f'<span class="formula-box text-slate-200 font-semibold">{symbol}</span>').classes('text-sm')
#             ui.label(name).classes('text-xs text-slate-400')
#             ui.label(desc).classes('text-xs text-slate-500')
    
#     def _criteria_card(self, title: str, desc: str, icon: str, color: str, is_active: bool):
#         """Create a termination criteria card."""
#         bg = f'{color}30' if is_active else 'transparent'
#         border = f'{color}' if is_active else '#475569'
        
#         with ui.card().classes('p-2').style(f'background: {bg}; border: 1px solid {border}; min-width: 140px'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon(icon, size='xs').style(f'color: {color}')
#                 ui.label(title).classes('text-xs font-semibold').style(f'color: {color if is_active else "#94a3b8"}')
#             ui.label(desc).classes('text-xs text-slate-500 mt-1')
    
#     def _get_crack_location(self) -> str:
#         """Get crack location from state."""
#         session = getattr(self._state, 'session', None)
#         if session and hasattr(session, 'crack_location'):
#             loc = session.crack_location
#             return loc.value if hasattr(loc, 'value') else str(loc)
#         return 'EXT'
    
#     def _get_crack_location_display(self, loc: str) -> str:
#         """Get display name for crack location."""
#         return {
#             'EXT': 'External', 'EXTERNAL': 'External',
#             'INT': 'Internal', 'INTERNAL': 'Internal',
#             'EMB': 'Embedded', 'EMBEDDED': 'Embedded',
#             'PLT': 'Plate', 'PLATE': 'Plate',
#             'EPL': 'Emb. Plate', 'EMBEDDED_PLATE': 'Emb. Plate',
#         }.get(loc, 'External')
    
#     def _get_environment(self) -> dict:
#         """Get environment settings from state."""
#         session = getattr(self._state, 'session', None)
#         env = 'MARINE'
#         cp = '-850'
#         in_weld = True
        
#         if session:
#             if hasattr(session, 'environment'):
#                 e = session.environment
#                 env = e.value if hasattr(e, 'value') else str(e)
#             if hasattr(session, 'cathodic_protection'):
#                 c = session.cathodic_protection
#                 cp = c.value if hasattr(c, 'value') else str(c)
#             if hasattr(session, 'in_weld'):
#                 in_weld = session.in_weld
        
#         return {'env': env, 'cp': cp, 'in_weld': in_weld}
    
#     def _render_crack_location_note(self, loc: str, color: str):
#         """Render crack-location-specific note."""
#         notes = {
#             'EMB': ('Embedded Crack', 'Crack depth (a) is halved internally for K calculation. Both crack tips grow toward surfaces.'),
#             'EMBEDDED': ('Embedded Crack', 'Crack depth (a) is halved internally for K calculation. Both crack tips grow toward surfaces.'),
#             'INT': ('Internal Surface', 'Uses tabulated geometry factors with interpolation. Different reference stress equation.'),
#             'INTERNAL': ('Internal Surface', 'Uses tabulated geometry factors with interpolation. Different reference stress equation.'),
#         }
        
#         if loc in notes:
#             title, desc = notes[loc]
#             with ui.card().classes('bg-purple-900/20 border border-purple-700/30 p-3 mt-2'):
#                 with ui.row().classes('items-start gap-2'):
#                     ui.icon('info', size='sm').classes('text-purple-400 mt-0.5')
#                     with ui.column().classes('gap-1'):
#                         ui.label(title).classes('text-purple-300 font-semibold text-sm')
#                         ui.label(desc).classes('text-slate-400 text-xs')
    
#     def _render_environment_note(self, env: dict, color: str):
#         """Render environment-specific note."""
#         env_name = env['env']
#         cp = env['cp']
#         in_weld = env['in_weld']
        
#         with ui.card().classes('bg-amber-900/20 border border-amber-700/30 p-3 mt-2'):
#             with ui.row().classes('items-start gap-2'):
#                 ui.icon('water_drop', size='sm').classes('text-amber-400 mt-0.5')
#                 with ui.column().classes('gap-1'):
#                     with ui.row().classes('gap-2 items-center'):
#                         ui.label('Environment:').classes('text-amber-300 font-semibold text-sm')
#                         ui.label(env_name).classes('value-pill text-xs text-amber-200')
#                         if env_name == 'MARINE':
#                             ui.label(f'CP: {cp}mV').classes('value-pill text-xs text-amber-200')
#                         ui.label('In weld' if in_weld else 'Parent').classes('value-pill text-xs text-amber-200')
#                     ui.label(
#                         'Paris law constants selected from BS7910 Table 8.1 based on environment and protection level.'
#                     ).classes('text-slate-400 text-xs')
    
#     # ===========================================================================
#     # SVG GENERATORS
#     # ===========================================================================
    
#     def _get_histogram_svg(self) -> str:
#         """Generate histogram combination SVG."""
#         return '''
#         <svg viewBox="0 0 400 100" class="w-full h-24" xmlns="http://www.w3.org/2000/svg">
#             <!-- VIV Histogram -->
#             <g transform="translate(20, 10)">
#                 <text x="45" y="0" fill="#94a3b8" font-size="10" text-anchor="middle">VIV</text>
#                 <rect x="10" y="35" width="12" height="25" fill="#3b82f6" rx="2"/>
#                 <rect x="25" y="25" width="12" height="35" fill="#3b82f6" rx="2"/>
#                 <rect x="40" y="15" width="12" height="45" fill="#3b82f6" rx="2"/>
#                 <rect x="55" y="30" width="12" height="30" fill="#3b82f6" rx="2"/>
#                 <rect x="70" y="40" width="12" height="20" fill="#3b82f6" rx="2"/>
#                 <line x1="5" y1="60" x2="90" y2="60" stroke="#475569" stroke-width="1"/>
#             </g>
            
#             <!-- Plus sign -->
#             <g transform="translate(130, 35)">
#                 <circle cx="15" cy="15" r="12" fill="#1e293b" stroke="#475569"/>
#                 <text x="15" y="20" fill="#94a3b8" font-size="16" text-anchor="middle">+</text>
#             </g>
            
#             <!-- WM Histogram -->
#             <g transform="translate(170, 10)">
#                 <text x="45" y="0" fill="#94a3b8" font-size="10" text-anchor="middle">Wave Motion</text>
#                 <rect x="10" y="40" width="12" height="20" fill="#8b5cf6" rx="2"/>
#                 <rect x="25" y="25" width="12" height="35" fill="#8b5cf6" rx="2"/>
#                 <rect x="40" y="10" width="12" height="50" fill="#8b5cf6" rx="2"/>
#                 <rect x="55" y="20" width="12" height="40" fill="#8b5cf6" rx="2"/>
#                 <rect x="70" y="35" width="12" height="25" fill="#8b5cf6" rx="2"/>
#                 <line x1="5" y1="60" x2="90" y2="60" stroke="#475569" stroke-width="1"/>
#             </g>
            
#             <!-- Arrow -->
#             <g transform="translate(280, 35)">
#                 <line x1="0" y1="15" x2="25" y2="15" stroke="#94a3b8" stroke-width="2"/>
#                 <polygon points="25,10 35,15 25,20" fill="#94a3b8"/>
#             </g>
            
#             <!-- Combined Histogram -->
#             <g transform="translate(310, 10)">
#                 <text x="35" y="0" fill="#94a3b8" font-size="10" text-anchor="middle">Combined</text>
#                 <rect x="5" y="35" width="10" height="25" fill="#3b82f6" rx="1"/>
#                 <rect x="5" y="45" width="10" height="15" fill="#8b5cf6" rx="1"/>
#                 <rect x="18" y="20" width="10" height="40" fill="#3b82f6" rx="1"/>
#                 <rect x="18" y="35" width="10" height="25" fill="#8b5cf6" rx="1"/>
#                 <rect x="31" y="10" width="10" height="50" fill="#3b82f6" rx="1"/>
#                 <rect x="31" y="25" width="10" height="35" fill="#8b5cf6" rx="1"/>
#                 <rect x="44" y="25" width="10" height="35" fill="#3b82f6" rx="1"/>
#                 <rect x="44" y="40" width="10" height="20" fill="#8b5cf6" rx="1"/>
#                 <rect x="57" y="40" width="10" height="20" fill="#3b82f6" rx="1"/>
#                 <rect x="57" y="50" width="10" height="10" fill="#8b5cf6" rx="1"/>
#                 <line x1="0" y1="60" x2="75" y2="60" stroke="#475569" stroke-width="1"/>
#                 <text x="37" y="75" fill="#64748b" font-size="8" text-anchor="middle">Δσ -></text>
#             </g>
#         </svg>
#         '''
    
#     def _get_crack_geometry_svg(self, loc: str) -> str:
#         """Generate crack geometry SVG based on location."""
#         is_embedded = loc in ['EMB', 'EMBEDDED', 'EPL', 'EMBEDDED_PLATE']
#         is_internal = loc in ['INT', 'INTERNAL']
        
#         if is_embedded:
#             return '''
#             <svg viewBox="0 0 300 80" class="w-full h-20" xmlns="http://www.w3.org/2000/svg">
#                 <!-- Wall cross-section -->
#                 <rect x="30" y="15" width="240" height="50" fill="none" stroke="#475569" stroke-width="2" rx="2"/>
#                 <text x="15" y="43" fill="#64748b" font-size="10">B</text>
                
#                 <!-- Surface labels -->
#                 <text x="150" y="10" fill="#64748b" font-size="9" text-anchor="middle">External Surface</text>
#                 <text x="150" y="75" fill="#64748b" font-size="9" text-anchor="middle">Internal Surface</text>
                
#                 <!-- Embedded crack -->
#                 <ellipse cx="150" cy="40" rx="35" ry="12" fill="#8b5cf620" stroke="#8b5cf6" stroke-width="2"/>
                
#                 <!-- Dimension lines -->
#                 <line x1="150" y1="28" x2="150" y2="52" stroke="#8b5cf6" stroke-width="1" stroke-dasharray="3"/>
#                 <text x="160" y="42" fill="#8b5cf6" font-size="10">a</text>
                
#                 <line x1="115" y1="25" x2="185" y2="25" stroke="#8b5cf6" stroke-width="1"/>
#                 <text x="150" y="22" fill="#8b5cf6" font-size="9" text-anchor="middle">2c</text>
                
#                 <!-- Embedment p -->
#                 <line x1="60" y1="15" x2="60" y2="28" stroke="#f59e0b" stroke-width="1"/>
#                 <text x="50" y="23" fill="#f59e0b" font-size="9">p</text>
#             </svg>
#             '''
#         else:
#             crack_y = 15 if not is_internal else 65
#             label_y = 10 if not is_internal else 75
#             other_label_y = 75 if not is_internal else 10
#             surface_name = 'Internal' if is_internal else 'External'
#             other_name = 'External' if is_internal else 'Internal'
            
#             return f'''
#             <svg viewBox="0 0 300 80" class="w-full h-20" xmlns="http://www.w3.org/2000/svg">
#                 <!-- Wall cross-section -->
#                 <rect x="30" y="15" width="240" height="50" fill="none" stroke="#475569" stroke-width="2" rx="2"/>
#                 <text x="15" y="43" fill="#64748b" font-size="10">B</text>
                
#                 <!-- Surface labels -->
#                 <text x="150" y="{label_y}" fill="#64748b" font-size="9" text-anchor="middle">{surface_name} Surface (crack side)</text>
#                 <text x="150" y="{other_label_y}" fill="#64748b" font-size="9" text-anchor="middle">{other_name} Surface</text>
                
#                 <!-- Surface crack -->
#                 <path d="M115 {crack_y} Q150 {crack_y + (25 if not is_internal else -25)} 185 {crack_y}" 
#                       fill="#8b5cf620" stroke="#8b5cf6" stroke-width="2"/>
                
#                 <!-- Dimension lines -->
#                 <line x1="150" y1="{crack_y}" x2="150" y2="{crack_y + (20 if not is_internal else -20)}" 
#                       stroke="#8b5cf6" stroke-width="1" stroke-dasharray="3"/>
#                 <text x="158" y="{crack_y + (12 if not is_internal else -8)}" fill="#8b5cf6" font-size="10">a</text>
                
#                 <line x1="115" y1="{crack_y + (-8 if not is_internal else 8)}" x2="185" y2="{crack_y + (-8 if not is_internal else 8)}" 
#                       stroke="#8b5cf6" stroke-width="1"/>
#                 <text x="150" y="{crack_y + (-12 if not is_internal else 18)}" fill="#8b5cf6" font-size="9" text-anchor="middle">2c</text>
#             </svg>
#             '''
    
#     def _get_fad_svg(self, kr: float, lr: float, failure_mode) -> str:
#         """Generate FAD diagram SVG."""
#         kr = kr if kr is not None else 0.3
#         lr = lr if lr is not None else 0.2
        
#         # Convert to pixel coordinates
#         px = 50 + min(lr, 1.2) * 180
#         py = 110 - min(kr, 1.1) * 85
        
#         # Point color
#         fm_str = failure_mode.value if failure_mode and hasattr(failure_mode, 'value') else ''
#         point_color = '#ef4444' if 'FAD' in fm_str else '#22c55e'
        
#         return f'''
#         <svg viewBox="0 0 300 130" class="w-full h-32" xmlns="http://www.w3.org/2000/svg">
#             <!-- Background grid -->
#             <defs>
#                 <pattern id="grid" width="30" height="20" patternUnits="userSpaceOnUse">
#                     <path d="M 30 0 L 0 0 0 20" fill="none" stroke="#334155" stroke-width="0.5"/>
#                 </pattern>
#             </defs>
#             <rect x="50" y="20" width="220" height="90" fill="url(#grid)"/>
            
#             <!-- Axes -->
#             <line x1="50" y1="110" x2="280" y2="110" stroke="#64748b" stroke-width="1.5"/>
#             <line x1="50" y1="110" x2="50" y2="15" stroke="#64748b" stroke-width="1.5"/>
            
#             <!-- Axis labels -->
#             <text x="165" y="125" fill="#94a3b8" font-size="11" text-anchor="middle">L_r</text>
#             <text x="25" y="65" fill="#94a3b8" font-size="11" text-anchor="middle" transform="rotate(-90 25 65)">K_r</text>
            
#             <!-- Safe region -->
#             <path d="M50 25 Q80 27 120 35 Q160 50 190 75 Q210 95 230 110 L50 110 Z" 
#                   fill="#10b98130"/>
            
#             <!-- FAD curve -->
#             <path d="M50 25 Q80 27 120 35 Q160 50 190 75 Q210 95 230 110" 
#                   fill="none" stroke="#10b981" stroke-width="2.5"/>
            
#             <!-- Lr_max line -->
#             <line x1="230" y1="110" x2="230" y2="15" stroke="#f59e0b" stroke-width="1" stroke-dasharray="4"/>
#             <text x="230" y="12" fill="#f59e0b" font-size="8" text-anchor="middle">L_r,max</text>
            
#             <!-- Safe label -->
#             <text x="100" y="80" fill="#10b981" font-size="12" font-weight="bold">SAFE</text>
            
#             <!-- Assessment point -->
#             <circle cx="{px}" cy="{py}" r="6" fill="{point_color}" stroke="white" stroke-width="2"/>
            
#             <!-- Dashed lines to point -->
#             <line x1="50" y1="{py}" x2="{px}" y2="{py}" stroke="{point_color}" stroke-width="1" stroke-dasharray="3"/>
#             <line x1="{px}" y1="110" x2="{px}" y2="{py}" stroke="{point_color}" stroke-width="1" stroke-dasharray="3"/>
            
#             <!-- Point label -->
#             <text x="{px + 10}" y="{py - 8}" fill="{point_color}" font-size="9">({lr:.2f}, {kr:.2f})</text>
#         </svg>
#         '''
    
#     def _get_paris_law_svg(self) -> str:
#         """Generate Paris law curve SVG."""
#         return '''
#         <svg viewBox="0 0 300 100" class="w-full h-24" xmlns="http://www.w3.org/2000/svg">
#             <!-- Axes (log-log) -->
#             <line x1="50" y1="85" x2="280" y2="85" stroke="#64748b" stroke-width="1.5"/>
#             <line x1="50" y1="85" x2="50" y2="10" stroke="#64748b" stroke-width="1.5"/>
            
#             <!-- Axis labels -->
#             <text x="165" y="98" fill="#94a3b8" font-size="10" text-anchor="middle">log(ΔK)</text>
#             <text x="20" y="50" fill="#94a3b8" font-size="10" text-anchor="middle" transform="rotate(-90 20 50)">log(da/dN)</text>
            
#             <!-- Threshold line -->
#             <line x1="80" y1="85" x2="80" y2="75" stroke="#64748b" stroke-width="1" stroke-dasharray="3"/>
#             <text x="80" y="92" fill="#64748b" font-size="7" text-anchor="middle">ΔK_th</text>
            
#             <!-- Transition line -->
#             <line x1="160" y1="85" x2="160" y2="35" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3"/>
#             <text x="160" y="92" fill="#f59e0b" font-size="7" text-anchor="middle">ΔK_tr</text>
            
#             <!-- Stage 1 (steeper slope) -->
#             <line x1="80" y1="75" x2="160" y2="45" stroke="#f59e0b" stroke-width="2.5"/>
#             <text x="110" y="55" fill="#f59e0b" font-size="9">Stage 1</text>
#             <text x="110" y="65" fill="#94a3b8" font-size="7">m₁ = 5.1</text>
            
#             <!-- Stage 2 (shallower slope) -->
#             <line x1="160" y1="45" x2="260" y2="25" stroke="#ea580c" stroke-width="2.5"/>
#             <text x="200" y="30" fill="#ea580c" font-size="9">Stage 2</text>
#             <text x="200" y="40" fill="#94a3b8" font-size="7">m₂ = 2.9</text>
            
#             <!-- No growth region -->
#             <rect x="50" y="75" width="30" height="10" fill="#47556940"/>
#             <text x="65" y="82" fill="#64748b" font-size="6" text-anchor="middle">No growth</text>
#         </svg>
#         '''
    
#     def _get_timeline_svg(self, life: float, failure_mode) -> str:
#         """Generate timeline SVG."""
#         life = life if life is not None else 0
#         max_years = 60
#         progress = min(life / max_years, 1.0) if life else 0
        
#         # Determine color based on failure mode
#         fm_str = failure_mode.value if failure_mode and hasattr(failure_mode, 'value') else ''
#         if 'FAD' in fm_str:
#             end_color = '#ef4444'
#             end_icon = '✕'
#         elif 'STABLE' in fm_str or 'MAX' in fm_str:
#             end_color = '#22c55e'
#             end_icon = 'OK'
#         else:
#             end_color = '#64748b'
#             end_icon = '?'
        
#         bar_width = 200 * progress
        
#         return f'''
#         <svg viewBox="0 0 300 60" class="w-full h-16" xmlns="http://www.w3.org/2000/svg">
#             <!-- Timeline bar background -->
#             <rect x="50" y="25" width="200" height="12" fill="#334155" rx="6"/>
            
#             <!-- Progress bar -->
#             <rect x="50" y="25" width="{bar_width}" height="12" fill="url(#timeGradient)" rx="6"/>
            
#             <!-- Gradient -->
#             <defs>
#                 <linearGradient id="timeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
#                     <stop offset="0%" stop-color="#3b82f6"/>
#                     <stop offset="100%" stop-color="{end_color}"/>
#                 </linearGradient>
#             </defs>
            
#             <!-- Start marker -->
#             <circle cx="50" cy="31" r="8" fill="#3b82f6" stroke="white" stroke-width="2"/>
#             <text x="50" y="50" fill="#94a3b8" font-size="9" text-anchor="middle">0</text>
            
#             <!-- End marker -->
#             <circle cx="{50 + bar_width}" cy="31" r="8" fill="{end_color}" stroke="white" stroke-width="2"/>
#             <text x="{50 + bar_width}" y="35" fill="white" font-size="10" text-anchor="middle">{end_icon}</text>
#             <text x="{50 + bar_width}" y="50" fill="{end_color}" font-size="9" text-anchor="middle" font-weight="bold">{life:.1f}</text>
            
#             <!-- Max years marker -->
#             <line x1="250" y1="20" x2="250" y2="42" stroke="#475569" stroke-width="1" stroke-dasharray="3"/>
#             <text x="250" y="55" fill="#64748b" font-size="8" text-anchor="middle">60 yrs</text>
            
#             <!-- Label -->
#             <text x="150" y="15" fill="#94a3b8" font-size="10" text-anchor="middle">Service Life Timeline</text>
#         </svg>
#         '''
    
#     def update(self):
#         """Update pipeline with current state."""
#         if self._active_stage:
#             self._detail_container.clear()
#             self._show_stage_detail(self._active_stage)






# """
# Multi-Level Zoomable Flowchart Pipeline.

# Interactive visualization that allows drilling down into calculation details
# with smooth transitions and data flow visualization.
# """

# from typing import Optional, Dict, Any, List, Tuple, TYPE_CHECKING
# from nicegui import ui
# from dataclasses import dataclass
# from enum import Enum
# import logging

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState

# logger = logging.getLogger(__name__)


# class ViewLevel(Enum):
#     """Hierarchy levels in the flowchart."""
#     OVERVIEW = "overview"           # Level 0: Bird's eye
#     MAIN_LOOP = "main_loop"         # Level 1: Year/Bin loop structure
#     K_CALCULATION = "k_calc"        # Level 2: K calculation details
#     FAD_CHECK = "fad_check"         # Level 2: FAD assessment details
#     CRACK_GROWTH = "crack_growth"   # Level 2: Paris law details
#     INPUTS = "inputs"               # Level 1: Input parameters
#     OUTPUTS = "outputs"             # Level 1: Results


# @dataclass
# class FlowNode:
#     """A node in the flowchart."""
#     id: str
#     label: str
#     icon: str
#     color: str
#     x: int
#     y: int
#     width: int = 140
#     height: int = 60
#     clickable: bool = True
#     target_view: Optional[ViewLevel] = None


# class CalculationPipelineFlowchart:
#     """Multi-level zoomable flowchart for calculation pipeline."""
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._current_view: ViewLevel = ViewLevel.OVERVIEW
#         self._view_history: List[ViewLevel] = []
#         self._content_container: Optional[ui.element] = None
#         self._breadcrumb_container: Optional[ui.element] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the main UI structure."""
#         ui.add_head_html('''
#         <style>
#             .flowchart-node {
#                 transition: all 0.3s ease;
#                 cursor: pointer;
#                 filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3));
#             }
#             .flowchart-node:hover {
#                 filter: drop-shadow(0 8px 15px rgba(0,0,0,0.4));
#                 transform: scale(1.03);
#             }
#             .flowchart-node.not-clickable {
#                 cursor: default;
#             }
#             .flowchart-node.not-clickable:hover {
#                 transform: none;
#             }
#             .flow-line {
#                 stroke-dasharray: 1000;
#                 stroke-dashoffset: 1000;
#                 animation: dash 2s ease forwards;
#             }
#             @keyframes dash {
#                 to { stroke-dashoffset: 0; }
#             }
#             .pulse-dot {
#                 animation: pulse 2s infinite;
#             }
#             @keyframes pulse {
#                 0%, 100% { opacity: 1; r: 4; }
#                 50% { opacity: 0.5; r: 6; }
#             }
#             .view-transition {
#                 animation: fadeSlide 0.4s ease;
#             }
#             @keyframes fadeSlide {
#                 from { opacity: 0; transform: translateY(-20px); }
#                 to { opacity: 1; transform: translateY(0); }
#             }
#             .breadcrumb-item {
#                 transition: all 0.2s ease;
#             }
#             .breadcrumb-item:hover {
#                 color: #60a5fa;
#             }
#             .info-card {
#                 backdrop-filter: blur(10px);
#                 background: rgba(30, 41, 59, 0.8);
#             }
#             .data-flow-arrow {
#                 animation: flowPulse 1.5s infinite;
#             }
#             @keyframes flowPulse {
#                 0%, 100% { opacity: 0.4; }
#                 50% { opacity: 1; }
#             }
#         </style>
#         ''')
        
#         with ui.expansion(
#             'Calculation Pipeline',
#             icon='account_tree',
#             value=False
#         ).classes('w-full'):
            
#             with ui.column().classes('w-full gap-2 p-4'):
#                 # Breadcrumb navigation
#                 self._breadcrumb_container = ui.row().classes('w-full items-center gap-2 mb-2')
#                 self._update_breadcrumb()
                
#                 # Main content area
#                 self._content_container = ui.column().classes('w-full view-transition')
#                 self._render_current_view()
    
#     def _update_breadcrumb(self):
#         """Update the breadcrumb navigation."""
#         self._breadcrumb_container.clear()
        
#         with self._breadcrumb_container:
#             # Home button
#             ui.button(
#                 icon='home',
#                 on_click=lambda: self._navigate_to(ViewLevel.OVERVIEW)
#             ).props('flat dense round').classes('text-slate-400')
            
#             # Build path
#             path = self._get_view_path()
#             for i, (view, label) in enumerate(path):
#                 ui.icon('chevron_right', size='xs').classes('text-slate-600')
#                 if i == len(path) - 1:
#                     # Current (not clickable)
#                     ui.label(label).classes('text-blue-400 font-semibold text-sm')
#                 else:
#                     # Clickable ancestor - use button styled as link
#                     ui.button(
#                         label,
#                         on_click=lambda v=view: self._navigate_to(v)
#                     ).props('flat dense').classes('breadcrumb-item text-slate-400 text-sm')
            
#             # Spacer
#             ui.element('div').classes('flex-grow')
            
#             # Hint
#             if self._current_view == ViewLevel.OVERVIEW:
#                 with ui.row().classes('items-center gap-1'):
#                     ui.icon('touch_app', size='xs').classes('text-blue-400')
#                     ui.label('Click any block to explore').classes('text-slate-500 text-xs')
    
#     def _get_view_path(self) -> List[Tuple[ViewLevel, str]]:
#         """Get the breadcrumb path for current view."""
#         paths = {
#             ViewLevel.OVERVIEW: [(ViewLevel.OVERVIEW, 'Overview')],
#             ViewLevel.INPUTS: [(ViewLevel.OVERVIEW, 'Overview'), (ViewLevel.INPUTS, 'Inputs')],
#             ViewLevel.OUTPUTS: [(ViewLevel.OVERVIEW, 'Overview'), (ViewLevel.OUTPUTS, 'Results')],
#             ViewLevel.MAIN_LOOP: [(ViewLevel.OVERVIEW, 'Overview'), (ViewLevel.MAIN_LOOP, 'Main Loop')],
#             ViewLevel.K_CALCULATION: [
#                 (ViewLevel.OVERVIEW, 'Overview'),
#                 (ViewLevel.MAIN_LOOP, 'Main Loop'),
#                 (ViewLevel.K_CALCULATION, 'K Calculation')
#             ],
#             ViewLevel.FAD_CHECK: [
#                 (ViewLevel.OVERVIEW, 'Overview'),
#                 (ViewLevel.MAIN_LOOP, 'Main Loop'),
#                 (ViewLevel.FAD_CHECK, 'FAD Check')
#             ],
#             ViewLevel.CRACK_GROWTH: [
#                 (ViewLevel.OVERVIEW, 'Overview'),
#                 (ViewLevel.MAIN_LOOP, 'Main Loop'),
#                 (ViewLevel.CRACK_GROWTH, 'Crack Growth')
#             ],
#         }
#         return paths.get(self._current_view, [(ViewLevel.OVERVIEW, 'Overview')])
    
#     def _navigate_to(self, view: ViewLevel):
#         """Navigate to a specific view."""
#         if view != self._current_view:
#             self._view_history.append(self._current_view)
#             self._current_view = view
#             self._update_breadcrumb()
#             self._render_current_view()
    
#     def _render_current_view(self):
#         """Render the current view."""
#         self._content_container.clear()
        
#         with self._content_container:
#             if self._current_view == ViewLevel.OVERVIEW:
#                 self._render_overview()
#             elif self._current_view == ViewLevel.INPUTS:
#                 self._render_inputs_view()
#             elif self._current_view == ViewLevel.OUTPUTS:
#                 self._render_outputs_view()
#             elif self._current_view == ViewLevel.MAIN_LOOP:
#                 self._render_main_loop_view()
#             elif self._current_view == ViewLevel.K_CALCULATION:
#                 self._render_k_calculation_view()
#             elif self._current_view == ViewLevel.FAD_CHECK:
#                 self._render_fad_check_view()
#             elif self._current_view == ViewLevel.CRACK_GROWTH:
#                 self._render_crack_growth_view()
    
#     # ===========================================================================
#     # LEVEL 0: OVERVIEW
#     # ===========================================================================
    
#     def _render_overview(self):
#         """Render the bird's eye overview."""
#         svg = '''
#         <svg viewBox="0 0 900 300" style="width: 100%; height: auto; min-height: 250px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <!-- Gradients -->
#                 <linearGradient id="inputGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#3b82f6"/>
#                     <stop offset="100%" stop-color="#1d4ed8"/>
#                 </linearGradient>
#                 <linearGradient id="loopGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#8b5cf6"/>
#                     <stop offset="100%" stop-color="#6d28d9"/>
#                 </linearGradient>
#                 <linearGradient id="outputGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#10b981"/>
#                     <stop offset="100%" stop-color="#059669"/>
#                 </linearGradient>
                
#                 <!-- Arrow marker -->
#                 <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
                
#                 <!-- Glow filter -->
#                 <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
#                     <feGaussianBlur stdDeviation="3" result="blur"/>
#                     <feMerge>
#                         <feMergeNode in="blur"/>
#                         <feMergeNode in="SourceGraphic"/>
#                     </feMerge>
#                 </filter>
#             </defs>
            
#             <!-- Background grid -->
#             <pattern id="smallGrid" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#smallGrid)"/>
            
#             <!-- Connection lines -->
#             <path d="M 230 150 L 320 150" stroke="#64748b" stroke-width="3" 
#                   marker-end="url(#arrowhead)" class="flow-line"/>
#             <path d="M 580 150 L 670 150" stroke="#64748b" stroke-width="3" 
#                   marker-end="url(#arrowhead)" class="flow-line"/>
            
#             <!-- Data flow labels -->
#             <text x="275" y="135" fill="#64748b" font-size="10" text-anchor="middle">geometry</text>
#             <text x="275" y="165" fill="#64748b" font-size="10" text-anchor="middle">material</text>
#             <text x="625" y="135" fill="#64748b" font-size="10" text-anchor="middle">life</text>
#             <text x="625" y="165" fill="#64748b" font-size="10" text-anchor="middle">crack size</text>
            
#             <!-- INPUTS Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('inputs')" style="cursor:pointer">
#                 <rect x="50" y="80" width="180" height="140" rx="12" fill="url(#inputGrad)" filter="url(#glow)"/>
#                 <rect x="50" y="80" width="180" height="140" rx="12" fill="none" stroke="#60a5fa" stroke-width="2"/>
                
#                 <!-- Icon -->
#                 <circle cx="140" cy="120" r="25" fill="rgba(255,255,255,0.15)"/>
#                 <text x="140" y="128" fill="white" font-size="24" text-anchor="middle">📥</text>
                
#                 <!-- Label -->
#                 <text x="140" y="165" fill="white" font-size="16" font-weight="bold" text-anchor="middle">INPUTS</text>
                
#                 <!-- Sub-items -->
#                 <text x="140" y="185" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">Geometry • Material</text>
#                 <text x="140" y="198" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">Environment • Loading</text>
                
#                 <!-- Click hint -->
#                 <circle cx="215" cy="95" r="10" fill="#fbbf24"/>
#                 <text x="215" y="99" fill="#1e293b" font-size="10" font-weight="bold" text-anchor="middle">-></text>
#             </g>
            
#             <!-- MAIN LOOP Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('main_loop')" style="cursor:pointer">
#                 <rect x="320" y="60" width="260" height="180" rx="12" fill="url(#loopGrad)" filter="url(#glow)"/>
#                 <rect x="320" y="60" width="260" height="180" rx="12" fill="none" stroke="#a78bfa" stroke-width="2"/>
                
#                 <!-- Loop indicator -->
#                 <path d="M 340 90 A 15 15 0 1 1 340 89.9" fill="none" stroke="rgba(255,255,255,0.5)" stroke-width="2"/>
#                 <polygon points="340,85 345,95 335,95" fill="rgba(255,255,255,0.5)"/>
                
#                 <!-- Icon -->
#                 <circle cx="450" cy="110" r="30" fill="rgba(255,255,255,0.15)"/>
#                 <text x="450" y="120" fill="white" font-size="28" text-anchor="middle">🔄</text>
                
#                 <!-- Label -->
#                 <text x="450" y="160" fill="white" font-size="18" font-weight="bold" text-anchor="middle">MAIN LOOP</text>
                
#                 <!-- Sub-structure preview -->
#                 <rect x="345" y="175" width="50" height="25" rx="4" fill="rgba(255,255,255,0.2)"/>
#                 <text x="370" y="192" fill="white" font-size="8" text-anchor="middle">K calc</text>
                
#                 <rect x="400" y="175" width="50" height="25" rx="4" fill="rgba(255,255,255,0.2)"/>
#                 <text x="425" y="192" fill="white" font-size="8" text-anchor="middle">FAD</text>
                
#                 <rect x="455" y="175" width="50" height="25" rx="4" fill="rgba(255,255,255,0.2)"/>
#                 <text x="480" y="192" fill="white" font-size="8" text-anchor="middle">Growth</text>
                
#                 <rect x="510" y="175" width="50" height="25" rx="4" fill="rgba(255,255,255,0.2)"/>
#                 <text x="535" y="192" fill="white" font-size="8" text-anchor="middle">Check</text>
                
#                 <!-- Iteration count -->
#                 <text x="450" y="225" fill="rgba(255,255,255,0.6)" font-size="10" text-anchor="middle">
#                     Year × Histogram Bins
#                 </text>
                
#                 <!-- Click hint -->
#                 <circle cx="565" cy="75" r="10" fill="#fbbf24"/>
#                 <text x="565" y="79" fill="#1e293b" font-size="10" font-weight="bold" text-anchor="middle">-></text>
#             </g>
            
#             <!-- OUTPUTS Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('outputs')" style="cursor:pointer">
#                 <rect x="670" y="80" width="180" height="140" rx="12" fill="url(#outputGrad)" filter="url(#glow)"/>
#                 <rect x="670" y="80" width="180" height="140" rx="12" fill="none" stroke="#34d399" stroke-width="2"/>
                
#                 <!-- Icon -->
#                 <circle cx="760" cy="120" r="25" fill="rgba(255,255,255,0.15)"/>
#                 <text x="760" y="128" fill="white" font-size="24" text-anchor="middle">📊</text>
                
#                 <!-- Label -->
#                 <text x="760" y="165" fill="white" font-size="16" font-weight="bold" text-anchor="middle">RESULTS</text>
                
#                 <!-- Sub-items -->
#                 <text x="760" y="185" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">Remaining Life</text>
#                 <text x="760" y="198" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">Failure Mode • Final Crack</text>
                
#                 <!-- Click hint -->
#                 <circle cx="835" cy="95" r="10" fill="#fbbf24"/>
#                 <text x="835" y="99" fill="#1e293b" font-size="10" font-weight="bold" text-anchor="middle">-></text>
#             </g>
            
#             <!-- Animated data particles -->
#             <circle class="pulse-dot" cx="275" cy="150" r="4" fill="#60a5fa"/>
#             <circle class="pulse-dot" cx="625" cy="150" r="4" fill="#34d399" style="animation-delay: 0.5s"/>
#         </svg>
#         '''
        
#         ui.html(svg)
        
#         # Navigation buttons as backup
#         with ui.row().classes('w-full justify-center gap-4 mt-4'):
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.INPUTS)).classes(
#                 'bg-blue-600 hover:bg-blue-700'
#             ):
#                 ui.icon('input').classes('mr-2')
#                 ui.label('Explore Inputs')
            
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.MAIN_LOOP)).classes(
#                 'bg-purple-600 hover:bg-purple-700'
#             ):
#                 ui.icon('loop').classes('mr-2')
#                 ui.label('Explore Main Loop')
            
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.OUTPUTS)).classes(
#                 'bg-green-600 hover:bg-green-700'
#             ):
#                 ui.icon('assessment').classes('mr-2')
#                 ui.label('View Results')
    
#     # ===========================================================================
#     # LEVEL 1: INPUTS VIEW
#     # ===========================================================================
    
#     def _render_inputs_view(self):
#         """Render the inputs detail view."""
#         # Get actual values from state
#         session = getattr(self._state, 'session', None)
        
#         svg = self._get_inputs_svg()
#         ui.html(svg)
        
#         # Input cards below the diagram
#         with ui.row().classes('w-full gap-4 mt-4 flex-wrap'):
#             # Geometry card
#             with ui.card().classes('flex-1 min-w-64 info-card p-4'):
#                 with ui.row().classes('items-center gap-2 mb-3'):
#                     ui.icon('straighten', size='sm').classes('text-blue-400')
#                     ui.label('Geometry').classes('font-bold text-white')
                
#                 self._input_value('OD', self._get_value(session, 'od_in', '{:.3f} in'))
#                 self._input_value('Wall Thickness', self._get_value(session, 'wall_thickness_in', '{:.3f} in'))
#                 self._input_value('Initial a', self._get_value(session, 'initial_crack_depth_in', '{:.4f} in'))
#                 self._input_value('Initial 2c', self._get_value(session, 'initial_crack_length_in', '{:.4f} in'))
#                 self._input_value('Crack Location', self._get_enum_value(session, 'crack_location'))
            
#             # Material card
#             with ui.card().classes('flex-1 min-w-64 info-card p-4'):
#                 with ui.row().classes('items-center gap-2 mb-3'):
#                     ui.icon('category', size='sm').classes('text-purple-400')
#                     ui.label('Material').classes('font-bold text-white')
                
#                 weld_type = self._get_enum_value(session, 'weld_type')
#                 self._input_value('Weld Type', weld_type)
                
#                 # Show derived properties
#                 if weld_type == 'B':
#                     self._input_value('σy', '555 MPa', derived=True)
#                     self._input_value('σu', '625 MPa', derived=True)
#                 else:
#                     self._input_value('σy', '529 MPa', derived=True)
#                     self._input_value('σu', '691 MPa', derived=True)
                
#                 self._input_value('K_mat', self._get_value(session, 'fracture_toughness_ksi_in', '{:.0f} ksi√in'))
            
#             # Environment card
#             with ui.card().classes('flex-1 min-w-64 info-card p-4'):
#                 with ui.row().classes('items-center gap-2 mb-3'):
#                     ui.icon('water_drop', size='sm').classes('text-cyan-400')
#                     ui.label('Environment').classes('font-bold text-white')
                
#                 env = self._get_enum_value(session, 'environment')
#                 self._input_value('Environment', env)
                
#                 if env == 'MARINE':
#                     self._input_value('CP Level', self._get_enum_value(session, 'cathodic_protection'))
                
#                 in_weld = getattr(session, 'in_weld', True) if session else True
#                 self._input_value('Crack in Weld?', 'Yes' if in_weld else 'No')
                
#                 # Show this affects Paris law
#                 with ui.row().classes('items-center gap-1 mt-2 pt-2 border-t border-slate-600'):
#                     ui.icon('arrow_forward', size='xs').classes('text-amber-400')
#                     ui.label('Determines Paris Law constants').classes('text-xs text-amber-400')
            
#             # Loading card
#             with ui.card().classes('flex-1 min-w-64 info-card p-4'):
#                 with ui.row().classes('items-center gap-2 mb-3'):
#                     ui.icon('bar_chart', size='sm').classes('text-amber-400')
#                     ui.label('Loading').classes('font-bold text-white')
                
#                 histogram = getattr(self._state, 'histogram', None)
                
#                 self._input_value('Zone', self._get_enum_value(histogram, 'zone') if histogram else '--')
                
#                 total_cycles = '--'
#                 if histogram and hasattr(histogram, 'total_cycles'):
#                     total_cycles = f'{histogram.total_cycles:,.0f}'
#                 self._input_value('Total Cycles/yr', total_cycles)
                
#                 num_bins = '--'
#                 if histogram and hasattr(histogram, 'num_bins'):
#                     num_bins = str(histogram.num_bins)
#                 self._input_value('Stress Bins', num_bins)
    
#     def _get_inputs_svg(self) -> str:
#         """Generate SVG for inputs view."""
#         return '''
#         <svg viewBox="0 0 800 200" style="width: 100%; height: auto; min-height: 180px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <linearGradient id="geoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#3b82f6"/>
#                     <stop offset="100%" stop-color="#1d4ed8"/>
#                 </linearGradient>
#                 <linearGradient id="matGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#8b5cf6"/>
#                     <stop offset="100%" stop-color="#6d28d9"/>
#                 </linearGradient>
#                 <linearGradient id="envGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#06b6d4"/>
#                     <stop offset="100%" stop-color="#0891b2"/>
#                 </linearGradient>
#                 <linearGradient id="loadGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#f59e0b"/>
#                     <stop offset="100%" stop-color="#d97706"/>
#                 </linearGradient>
#                 <marker id="arr" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
#             </defs>
            
#             <!-- Grid background -->
#             <pattern id="grid2" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#grid2)"/>
            
#             <!-- Input boxes -->
#             <g class="flowchart-node not-clickable">
#                 <rect x="30" y="40" width="140" height="70" rx="8" fill="url(#geoGrad)"/>
#                 <text x="100" y="65" fill="white" font-size="12" font-weight="bold" text-anchor="middle">GEOMETRY</text>
#                 <text x="100" y="82" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">OD, Wall, Crack</text>
#                 <text x="100" y="95" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Location</text>
#             </g>
            
#             <g class="flowchart-node not-clickable">
#                 <rect x="30" y="125" width="140" height="55" rx="8" fill="url(#matGrad)"/>
#                 <text x="100" y="150" fill="white" font-size="12" font-weight="bold" text-anchor="middle">MATERIAL</text>
#                 <text x="100" y="167" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Weld Type, K_mat</text>
#             </g>
            
#             <g class="flowchart-node not-clickable">
#                 <rect x="200" y="40" width="140" height="70" rx="8" fill="url(#envGrad)"/>
#                 <text x="270" y="65" fill="white" font-size="12" font-weight="bold" text-anchor="middle">ENVIRONMENT</text>
#                 <text x="270" y="82" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Air/Marine, CP</text>
#                 <text x="270" y="95" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">In-weld/Parent</text>
#             </g>
            
#             <g class="flowchart-node not-clickable">
#                 <rect x="200" y="125" width="140" height="55" rx="8" fill="url(#loadGrad)"/>
#                 <text x="270" y="150" fill="white" font-size="12" font-weight="bold" text-anchor="middle">LOADING</text>
#                 <text x="270" y="167" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">VIV + Wave Histogram</text>
#             </g>
            
#             <!-- Arrows to derived -->
#             <path d="M 170 75 L 400 75 L 400 60" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr)"/>
#             <path d="M 170 152 L 380 152 L 380 85 L 400 85" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr)"/>
#             <path d="M 340 75 L 380 75 L 380 110 L 400 110" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr)"/>
#             <path d="M 340 152 L 400 152" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr)"/>
            
#             <!-- Derived quantities box -->
#             <rect x="400" y="35" width="180" height="135" rx="10" fill="#1e293b" stroke="#475569" stroke-width="2"/>
#             <text x="490" y="55" fill="#94a3b8" font-size="11" font-weight="bold" text-anchor="middle">DERIVED CONSTANTS</text>
            
#             <text x="420" y="78" fill="#60a5fa" font-size="10">-> BS7910 Equations</text>
#             <text x="420" y="98" fill="#a78bfa" font-size="10">-> σy, σu, Lr_max</text>
#             <text x="420" y="118" fill="#22d3d1" font-size="10">-> Paris: C, m, ΔK_th</text>
#             <text x="420" y="138" fill="#fbbf24" font-size="10">-> Stress bins (Pm)</text>
#             <text x="420" y="158" fill="#94a3b8" font-size="10">-> km = 1.1 (fixed)</text>
            
#             <!-- Arrow to main loop -->
#             <path d="M 580 100 L 650 100" stroke="#64748b" stroke-width="3" fill="none" marker-end="url(#arr)"/>
            
#             <!-- Main loop indicator -->
#             <rect x="650" y="60" width="120" height="80" rx="10" fill="#6d28d9" stroke="#a78bfa" stroke-width="2"/>
#             <text x="710" y="95" fill="white" font-size="12" font-weight="bold" text-anchor="middle">MAIN</text>
#             <text x="710" y="112" fill="white" font-size="12" font-weight="bold" text-anchor="middle">LOOP</text>
#             <text x="710" y="130" fill="rgba(255,255,255,0.6)" font-size="9" text-anchor="middle">-></text>
#         </svg>
#         '''
    
#     # ===========================================================================
#     # LEVEL 1: MAIN LOOP VIEW
#     # ===========================================================================
    
#     def _render_main_loop_view(self):
#         """Render the main loop structure."""
#         svg = '''
#         <svg viewBox="0 0 900 400" style="width: 100%; height: auto; min-height: 350px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <linearGradient id="kGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#8b5cf6"/>
#                     <stop offset="100%" stop-color="#6d28d9"/>
#                 </linearGradient>
#                 <linearGradient id="fadGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#10b981"/>
#                     <stop offset="100%" stop-color="#059669"/>
#                 </linearGradient>
#                 <linearGradient id="growthGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#f59e0b"/>
#                     <stop offset="100%" stop-color="#d97706"/>
#                 </linearGradient>
#                 <linearGradient id="checkGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#ef4444"/>
#                     <stop offset="100%" stop-color="#dc2626"/>
#                 </linearGradient>
#                 <marker id="arr2" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
#                 <marker id="arrGreen" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#22c55e"/>
#                 </marker>
#                 <marker id="arrRed" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#ef4444"/>
#                 </marker>
#             </defs>
            
#             <!-- Background -->
#             <pattern id="grid3" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#grid3)"/>
            
#             <!-- Year Loop Container -->
#             <rect x="30" y="20" width="840" height="360" rx="15" fill="none" stroke="#475569" stroke-width="2" stroke-dasharray="8"/>
#             <text x="60" y="45" fill="#94a3b8" font-size="14" font-weight="bold">YEAR LOOP</text>
#             <text x="170" y="45" fill="#64748b" font-size="12">(year = 0 to 60)</text>
            
#             <!-- Histogram Bin Loop Container -->
#             <rect x="60" y="60" width="780" height="280" rx="12" fill="rgba(139,92,246,0.1)" stroke="#8b5cf6" stroke-width="2"/>
#             <text x="90" y="85" fill="#a78bfa" font-size="13" font-weight="bold">HISTOGRAM BIN LOOP</text>
#             <text x="260" y="85" fill="#7c3aed" font-size="11">(for each Δσ, N_cycles)</text>
            
#             <!-- Current crack state -->
#             <rect x="80" y="100" width="120" height="50" rx="6" fill="#1e293b" stroke="#475569"/>
#             <text x="140" y="120" fill="#94a3b8" font-size="10" text-anchor="middle">Current Crack</text>
#             <text x="140" y="138" fill="#e2e8f0" font-size="11" text-anchor="middle" font-weight="bold">a, c</text>
            
#             <!-- K Calculation Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('k_calc')" style="cursor:pointer">
#                 <rect x="240" y="100" width="130" height="80" rx="10" fill="url(#kGrad)"/>
#                 <text x="305" y="130" fill="white" font-size="13" font-weight="bold" text-anchor="middle">K Calculation</text>
#                 <text x="305" y="150" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">K = M·fw·kt·Mk·Mm·σ·√πa</text>
#                 <text x="305" y="168" fill="rgba(255,255,255,0.5)" font-size="8" text-anchor="middle">Click to explore -></text>
#             </g>
            
#             <!-- Arrow K to FAD -->
#             <path d="M 370 140 L 410 140" stroke="#64748b" stroke-width="2" marker-end="url(#arr2)"/>
#             <text x="390" y="130" fill="#64748b" font-size="9" text-anchor="middle">K</text>
            
#             <!-- FAD Check Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('fad_check')" style="cursor:pointer">
#                 <rect x="410" y="100" width="130" height="80" rx="10" fill="url(#fadGrad)"/>
#                 <text x="475" y="125" fill="white" font-size="13" font-weight="bold" text-anchor="middle">FAD Check</text>
#                 <text x="475" y="145" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Kr vs f(Lr)</text>
#                 <text x="475" y="160" fill="rgba(255,255,255,0.5)" font-size="8" text-anchor="middle">STATIC loads</text>
#                 <text x="475" y="175" fill="rgba(255,255,255,0.5)" font-size="8" text-anchor="middle">Click to explore -></text>
#             </g>
            
#             <!-- FAD Decision Diamond -->
#             <polygon points="605,140 640,110 675,140 640,170" fill="#1e293b" stroke="#10b981" stroke-width="2"/>
#             <text x="640" y="138" fill="#10b981" font-size="9" text-anchor="middle">Safe?</text>
#             <text x="640" y="150" fill="#10b981" font-size="9" text-anchor="middle">OK/X</text>
            
#             <!-- Arrow FAD to Diamond -->
#             <path d="M 540 140 L 605 140" stroke="#64748b" stroke-width="2" marker-end="url(#arr2)"/>
            
#             <!-- FAIL path -->
#             <path d="M 675 140 L 750 140 L 750 50" stroke="#ef4444" stroke-width="2" marker-end="url(#arrRed)"/>
#             <text x="700" y="130" fill="#ef4444" font-size="10">FAIL</text>
#             <rect x="700" y="20" width="100" height="30" rx="5" fill="#ef4444"/>
#             <text x="750" y="40" fill="white" font-size="10" text-anchor="middle" font-weight="bold">TERMINATE</text>
            
#             <!-- SAFE path down -->
#             <path d="M 640 170 L 640 220" stroke="#22c55e" stroke-width="2" marker-end="url(#arrGreen)"/>
#             <text x="655" y="195" fill="#22c55e" font-size="10">SAFE</text>
            
#             <!-- Crack Growth Block -->
#             <g class="flowchart-node" onclick="window.navigateTo('crack_growth')" style="cursor:pointer">
#                 <rect x="575" y="220" width="130" height="80" rx="10" fill="url(#growthGrad)"/>
#                 <text x="640" y="250" fill="white" font-size="13" font-weight="bold" text-anchor="middle">Crack Growth</text>
#                 <text x="640" y="270" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">da/dN = C·ΔK^m</text>
#                 <text x="640" y="290" fill="rgba(255,255,255,0.5)" font-size="8" text-anchor="middle">Click to explore -></text>
#             </g>
            
#             <!-- Arrow Growth to Update -->
#             <path d="M 575 260 L 490 260" stroke="#64748b" stroke-width="2" marker-end="url(#arr2)"/>
#             <text x="530" y="250" fill="#64748b" font-size="9" text-anchor="middle">Δa, Δc</text>
            
#             <!-- Update crack -->
#             <rect x="350" y="235" width="140" height="50" rx="6" fill="#1e293b" stroke="#f59e0b"/>
#             <text x="420" y="255" fill="#fbbf24" font-size="10" text-anchor="middle">Update Crack</text>
#             <text x="420" y="272" fill="#e2e8f0" font-size="10" text-anchor="middle">a += Δa, c += Δc</text>
            
#             <!-- Termination Check Block -->
#             <g class="flowchart-node not-clickable">
#                 <rect x="175" y="220" width="130" height="80" rx="10" fill="url(#checkGrad)"/>
#                 <text x="240" y="245" fill="white" font-size="12" font-weight="bold" text-anchor="middle">Check Limits</text>
#                 <text x="240" y="262" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">a ≥ B?</text>
#                 <text x="240" y="277" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Geometry valid?</text>
#                 <text x="240" y="292" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">Year > 60?</text>
#             </g>
            
#             <!-- Arrow Update to Check -->
#             <path d="M 350 260 L 305 260" stroke="#64748b" stroke-width="2" marker-end="url(#arr2)"/>
            
#             <!-- Loop back arrow -->
#             <path d="M 175 260 L 100 260 L 100 140 L 200 140 L 200 125 L 240 125" 
#                   stroke="#22c55e" stroke-width="2" fill="none" marker-end="url(#arrGreen)" stroke-dasharray="5"/>
#             <text x="110" y="200" fill="#22c55e" font-size="9" transform="rotate(-90 110 200)">Continue</text>
            
#             <!-- Terminate from check -->
#             <path d="M 240 300 L 240 345" stroke="#ef4444" stroke-width="2" marker-end="url(#arrRed)"/>
#             <rect x="180" y="345" width="120" height="25" rx="5" fill="#ef4444"/>
#             <text x="240" y="362" fill="white" font-size="10" text-anchor="middle" font-weight="bold">TERMINATE</text>
#         </svg>
#         '''
        
#         ui.html(svg)
        
#         # Navigation buttons
#         with ui.row().classes('w-full justify-center gap-4 mt-4'):
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.K_CALCULATION)).classes(
#                 'bg-purple-600 hover:bg-purple-700'
#             ):
#                 ui.icon('functions').classes('mr-2')
#                 ui.label('K Calculation Details')
            
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.FAD_CHECK)).classes(
#                 'bg-green-600 hover:bg-green-700'
#             ):
#                 ui.icon('gps_fixed').classes('mr-2')
#                 ui.label('FAD Check Details')
            
#             with ui.button(on_click=lambda: self._navigate_to(ViewLevel.CRACK_GROWTH)).classes(
#                 'bg-amber-600 hover:bg-amber-700'
#             ):
#                 ui.icon('trending_up').classes('mr-2')
#                 ui.label('Crack Growth Details')
    
#     # ===========================================================================
#     # LEVEL 2: K CALCULATION VIEW
#     # ===========================================================================
    
#     def _render_k_calculation_view(self):
#         """Render the K calculation details."""
#         session = getattr(self._state, 'session', None)
#         crack_loc = self._get_enum_value(session, 'crack_location') if session else 'EXTERNAL'
        
#         svg = f'''
#         <svg viewBox="0 0 900 350" style="width: 100%; height: auto; min-height: 320px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <marker id="arr3" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
#                 <linearGradient id="activeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
#                     <stop offset="0%" stop-color="#8b5cf6"/>
#                     <stop offset="100%" stop-color="#6d28d9"/>
#                 </linearGradient>
#             </defs>
            
#             <!-- Background -->
#             <pattern id="grid4" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#grid4)"/>
            
#             <!-- Title -->
#             <text x="450" y="25" fill="#a78bfa" font-size="16" font-weight="bold" text-anchor="middle">
#                 K = M · fw · kt · Mk · km · Mm · σ · √(πa)
#             </text>
            
#             <!-- Inputs on left -->
#             <text x="60" y="55" fill="#94a3b8" font-size="12" font-weight="bold">INPUTS</text>
            
#             <rect x="30" y="70" width="100" height="35" rx="5" fill="#1e293b" stroke="#3b82f6"/>
#             <text x="80" y="92" fill="#60a5fa" font-size="10" text-anchor="middle">a, c (crack)</text>
            
#             <rect x="30" y="115" width="100" height="35" rx="5" fill="#1e293b" stroke="#3b82f6"/>
#             <text x="80" y="137" fill="#60a5fa" font-size="10" text-anchor="middle">B, Ri, Ro</text>
            
#             <rect x="30" y="160" width="100" height="35" rx="5" fill="#1e293b" stroke="#22d3d1"/>
#             <text x="80" y="182" fill="#22d3d1" font-size="10" text-anchor="middle">Crack Location</text>
            
#             <rect x="30" y="205" width="100" height="35" rx="5" fill="#1e293b" stroke="#fbbf24"/>
#             <text x="80" y="227" fill="#fbbf24" font-size="10" text-anchor="middle">Pm (stress)</text>
            
#             <!-- Crack Location Branch -->
#             <text x="220" y="55" fill="#94a3b8" font-size="12" font-weight="bold">GEOMETRY FACTOR BRANCH</text>
            
#             <!-- Branch lines -->
#             <path d="M 130 177 L 170 177 L 170 90" stroke="#22d3d1" stroke-width="2" fill="none"/>
#             <path d="M 170 90 L 200 90" stroke="#22d3d1" stroke-width="2" marker-end="url(#arr3)"/>
#             <path d="M 170 130 L 200 130" stroke="#22d3d1" stroke-width="2" marker-end="url(#arr3)"/>
#             <path d="M 170 170 L 200 170" stroke="#22d3d1" stroke-width="2" marker-end="url(#arr3)"/>
#             <path d="M 170 210 L 200 210" stroke="#22d3d1" stroke-width="2" marker-end="url(#arr3)"/>
#             <path d="M 170 250 L 200 250" stroke="#22d3d1" stroke-width="2" marker-end="url(#arr3)"/>
#             <path d="M 170 177 L 170 250" stroke="#22d3d1" stroke-width="2" fill="none"/>
            
#             <!-- Branch options (highlight active) -->
#             {"<rect x='200' y='70' width='130' height='40' rx='6' fill='url(#activeGrad)'/>" if crack_loc == 'EXTERNAL' else "<rect x='200' y='70' width='130' height='40' rx='6' fill='#1e293b' stroke='#475569'/>"}
#             <text x="265" y="87" fill="{'white' if crack_loc == 'EXTERNAL' else '#94a3b8'}" font-size="10" text-anchor="middle" font-weight="bold">EXTERNAL</text>
#             <text x="265" y="102" fill="{'rgba(255,255,255,0.7)' if crack_loc == 'EXTERNAL' else '#64748b'}" font-size="8" text-anchor="middle">M.7.3.4 + P.10.4</text>
            
#             {"<rect x='200' y='115' width='130' height='40' rx='6' fill='url(#activeGrad)'/>" if crack_loc == 'INTERNAL' else "<rect x='200' y='115' width='130' height='40' rx='6' fill='#1e293b' stroke='#475569'/>"}
#             <text x="265" y="132" fill="{'white' if crack_loc == 'INTERNAL' else '#94a3b8'}" font-size="10" text-anchor="middle" font-weight="bold">INTERNAL</text>
#             <text x="265" y="147" fill="{'rgba(255,255,255,0.7)' if crack_loc == 'INTERNAL' else '#64748b'}" font-size="8" text-anchor="middle">M.7.3.2 + P.10.2 (table!)</text>
            
#             {"<rect x='200' y='160' width='130' height='40' rx='6' fill='url(#activeGrad)'/>" if crack_loc == 'EMBEDDED' else "<rect x='200' y='160' width='130' height='40' rx='6' fill='#1e293b' stroke='#475569'/>"}
#             <text x="265" y="177" fill="{'white' if crack_loc == 'EMBEDDED' else '#94a3b8'}" font-size="10" text-anchor="middle" font-weight="bold">EMBEDDED</text>
#             <text x="265" y="192" fill="{'rgba(255,255,255,0.7)' if crack_loc == 'EMBEDDED' else '#64748b'}" font-size="8" text-anchor="middle">M.7.3.6 + P.10.6 (a÷2!)</text>
            
#             {"<rect x='200' y='205' width='130' height='40' rx='6' fill='url(#activeGrad)'/>" if crack_loc == 'PLATE' else "<rect x='200' y='205' width='130' height='40' rx='6' fill='#1e293b' stroke='#475569'/>"}
#             <text x="265" y="222" fill="{'white' if crack_loc == 'PLATE' else '#94a3b8'}" font-size="10" text-anchor="middle" font-weight="bold">PLATE</text>
#             <text x="265" y="237" fill="{'rgba(255,255,255,0.7)' if crack_loc == 'PLATE' else '#64748b'}" font-size="8" text-anchor="middle">M.4.1 + P.6.1</text>
            
#             {"<rect x='200' y='250' width='130' height='40' rx='6' fill='url(#activeGrad)'/>" if crack_loc == 'EMBEDDED_PLATE' else "<rect x='200' y='250' width='130' height='40' rx='6' fill='#1e293b' stroke='#475569'/>"}
#             <text x="265" y="267" fill="{'white' if crack_loc == 'EMBEDDED_PLATE' else '#94a3b8'}" font-size="10" text-anchor="middle" font-weight="bold">EMB. PLATE</text>
#             <text x="265" y="282" fill="{'rgba(255,255,255,0.7)' if crack_loc == 'EMBEDDED_PLATE' else '#64748b'}" font-size="8" text-anchor="middle">M.4.3 + P.6.3</text>
            
#             <!-- Arrow from branch to Mm -->
#             <path d="M 330 90 L 380 90 L 380 145 L 420 145" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr3)"/>
#             <path d="M 330 130 L 380 130 L 380 145" stroke="#64748b" stroke-width="2" fill="none"/>
#             <path d="M 330 170 L 380 170 L 380 145" stroke="#64748b" stroke-width="2" fill="none"/>
#             <path d="M 330 210 L 380 210 L 380 145" stroke="#64748b" stroke-width="2" fill="none"/>
#             <path d="M 330 270 L 380 270 L 380 145" stroke="#64748b" stroke-width="2" fill="none"/>
            
#             <!-- Factors -->
#             <text x="530" y="55" fill="#94a3b8" font-size="12" font-weight="bold">FACTORS</text>
            
#             <rect x="420" y="70" width="80" height="40" rx="5" fill="#8b5cf6"/>
#             <text x="460" y="87" fill="white" font-size="10" text-anchor="middle" font-weight="bold">Mm</text>
#             <text x="460" y="102" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">Geometry</text>
            
#             <rect x="420" y="120" width="80" height="40" rx="5" fill="#8b5cf6"/>
#             <text x="460" y="137" fill="white" font-size="10" text-anchor="middle" font-weight="bold">Mk</text>
#             <text x="460" y="152" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">Weld toe</text>
            
#             <rect x="420" y="170" width="80" height="40" rx="5" fill="#3b82f6"/>
#             <text x="460" y="187" fill="white" font-size="10" text-anchor="middle" font-weight="bold">fw</text>
#             <text x="460" y="202" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">Finite width</text>
            
#             <rect x="510" y="70" width="80" height="40" rx="5" fill="#3b82f6"/>
#             <text x="550" y="87" fill="white" font-size="10" text-anchor="middle" font-weight="bold">M</text>
#             <text x="550" y="102" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">Bulging</text>
            
#             <rect x="510" y="120" width="80" height="40" rx="5" fill="#f59e0b"/>
#             <text x="550" y="137" fill="white" font-size="10" text-anchor="middle" font-weight="bold">kt</text>
#             <text x="550" y="152" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">SCF</text>
            
#             <rect x="510" y="170" width="80" height="40" rx="5" fill="#64748b"/>
#             <text x="550" y="187" fill="white" font-size="10" text-anchor="middle" font-weight="bold">km</text>
#             <text x="550" y="202" fill="rgba(255,255,255,0.6)" font-size="8" text-anchor="middle">= 1.1 (fixed)</text>
            
#             <!-- Mk note for embedded -->
#             <rect x="420" y="220" width="170" height="35" rx="5" fill="#1e293b" stroke="#f59e0b" stroke-dasharray="4"/>
#             <text x="505" y="235" fill="#fbbf24" font-size="9" text-anchor="middle">! Embedded/Plate:</text>
#             <text x="505" y="248" fill="#fbbf24" font-size="9" text-anchor="middle">Mk = 1.0 (no weld effect)</text>
            
#             <!-- Assembly -->
#             <text x="750" y="55" fill="#94a3b8" font-size="12" font-weight="bold">ASSEMBLY</text>
            
#             <path d="M 590 110 L 650 110 L 650 130 L 690 130" stroke="#64748b" stroke-width="2" fill="none" marker-end="url(#arr3)"/>
            
#             <rect x="690" y="90" width="180" height="80" rx="10" fill="#1e293b" stroke="#a78bfa" stroke-width="2"/>
#             <text x="780" y="115" fill="#e2e8f0" font-size="11" text-anchor="middle">K = M · fw · kt · Mk</text>
#             <text x="780" y="135" fill="#e2e8f0" font-size="11" text-anchor="middle">    · km · Mm · Pm · √(πa)</text>
#             <text x="780" y="158" fill="#a78bfa" font-size="10" text-anchor="middle" font-weight="bold">-> K (MPa√mm)</text>
            
#             <!-- Output arrows -->
#             <path d="M 780 170 L 780 200" stroke="#64748b" stroke-width="2" marker-end="url(#arr3)"/>
            
#             <rect x="680" y="200" width="90" height="40" rx="5" fill="#10b981"/>
#             <text x="725" y="217" fill="white" font-size="10" text-anchor="middle" font-weight="bold">To FAD</text>
#             <text x="725" y="232" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">(static K)</text>
            
#             <rect x="780" y="200" width="90" height="40" rx="5" fill="#f59e0b"/>
#             <text x="825" y="217" fill="white" font-size="10" text-anchor="middle" font-weight="bold">To Growth</text>
#             <text x="825" y="232" fill="rgba(255,255,255,0.7)" font-size="8" text-anchor="middle">(fatigue K)</text>
            
#             <!-- Legend -->
#             <rect x="30" y="280" width="150" height="60" rx="5" fill="#1e293b" stroke="#475569"/>
#             <text x="105" y="298" fill="#94a3b8" font-size="10" text-anchor="middle" font-weight="bold">Your Selection:</text>
#             <text x="105" y="315" fill="#a78bfa" font-size="11" text-anchor="middle" font-weight="bold">{crack_loc}</text>
#             <text x="105" y="332" fill="#64748b" font-size="8" text-anchor="middle">(highlighted in purple)</text>
#         </svg>
#         '''
        
#         ui.html(svg)
        
#         # Special notes for specific crack types
#         with ui.row().classes('w-full gap-4 mt-4'):
#             if crack_loc == 'EMBEDDED':
#                 with ui.card().classes('flex-1 bg-amber-900/20 border border-amber-600 p-3'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('warning', size='sm').classes('text-amber-400')
#                         ui.label('Embedded Crack Special Handling').classes('font-bold text-amber-300')
#                     ui.label(
#                         'For K calculation, crack depth a is halved internally (a_calc = a/2) because '
#                         'the crack is symmetric. Both tips grow toward surfaces, so growth rate is 2×.'
#                     ).classes('text-slate-300 text-sm mt-2')
            
#             elif crack_loc == 'INTERNAL':
#                 with ui.card().classes('flex-1 bg-cyan-900/20 border border-cyan-600 p-3'):
#                     with ui.row().classes('items-center gap-2'):
#                         ui.icon('info', size='sm').classes('text-cyan-400')
#                         ui.label('Internal Surface Note').classes('font-bold text-cyan-300')
#                     ui.label(
#                         'Uses TABLE INTERPOLATION for geometry factors (M.7.3.2) unlike other types '
#                         'which use closed-form equations. Also fw = 1.0 always for internal cracks.'
#                     ).classes('text-slate-300 text-sm mt-2')
    
#     # ===========================================================================
#     # LEVEL 2: FAD CHECK VIEW
#     # ===========================================================================
    
#     def _render_fad_check_view(self):
#         """Render the FAD check details."""
#         result = getattr(self._state, 'analysis', None)
#         kr = getattr(result, 'final_Kr', 0.3) if result else 0.3
#         lr = getattr(result, 'final_Lr', 0.5) if result else 0.5
        
#         svg = f'''
#         <svg viewBox="0 0 900 380" style="width: 100%; height: auto; min-height: 340px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <marker id="arr4" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
#             </defs>
            
#             <!-- Background -->
#             <pattern id="grid5" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#grid5)"/>
            
#             <!-- Title -->
#             <text x="450" y="25" fill="#34d399" font-size="16" font-weight="bold" text-anchor="middle">
#                 Failure Assessment Diagram (BS7910 Option 1)
#             </text>
            
#             <!-- Important note -->
#             <rect x="30" y="40" width="300" height="45" rx="6" fill="#fef3c7" stroke="#f59e0b"/>
#             <text x="180" y="58" fill="#92400e" font-size="11" text-anchor="middle" font-weight="bold">! IMPORTANT: FAD uses STATIC loads!</text>
#             <text x="180" y="75" fill="#92400e" font-size="10" text-anchor="middle">Pm0 = 0.8×σy = 444 MPa, Pb0 = 0</text>
            
#             <!-- Left side: Kr calculation -->
#             <text x="100" y="105" fill="#94a3b8" font-size="12" font-weight="bold">Kr CALCULATION</text>
            
#             <rect x="30" y="115" width="140" height="35" rx="5" fill="#1e293b" stroke="#8b5cf6"/>
#             <text x="100" y="137" fill="#a78bfa" font-size="10" text-anchor="middle">K (from K calc)</text>
            
#             <path d="M 100 150 L 100 175" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="30" y="175" width="140" height="50" rx="5" fill="#1e293b" stroke="#475569"/>
#             <text x="100" y="195" fill="#e2e8f0" font-size="10" text-anchor="middle">K_static at Pm0</text>
#             <text x="100" y="212" fill="#64748b" font-size="9" text-anchor="middle">(not fatigue Pm!)</text>
            
#             <path d="M 100 225 L 100 250" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="30" y="250" width="140" height="35" rx="5" fill="#1e293b" stroke="#3b82f6"/>
#             <text x="100" y="272" fill="#60a5fa" font-size="10" text-anchor="middle">K_mat (input)</text>
            
#             <path d="M 100 285 L 100 310" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="30" y="310" width="140" height="45" rx="6" fill="#8b5cf6"/>
#             <text x="100" y="330" fill="white" font-size="11" text-anchor="middle" font-weight="bold">Kr = K / K_mat</text>
#             <text x="100" y="347" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">= {kr:.3f}</text>
            
#             <!-- Middle: Lr calculation -->
#             <text x="280" y="105" fill="#94a3b8" font-size="12" font-weight="bold">Lr CALCULATION</text>
            
#             <rect x="210" y="115" width="140" height="35" rx="5" fill="#1e293b" stroke="#f59e0b"/>
#             <text x="280" y="137" fill="#fbbf24" font-size="10" text-anchor="middle">a, c (crack size)</text>
            
#             <path d="M 280 150 L 280 175" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="210" y="175" width="140" height="50" rx="5" fill="#1e293b" stroke="#475569"/>
#             <text x="280" y="195" fill="#e2e8f0" font-size="10" text-anchor="middle">σ_ref from Annex P</text>
#             <text x="280" y="212" fill="#64748b" font-size="9" text-anchor="middle">(at Pm0, Pb0)</text>
            
#             <path d="M 280 225 L 280 250" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="210" y="250" width="140" height="35" rx="5" fill="#1e293b" stroke="#a78bfa"/>
#             <text x="280" y="272" fill="#a78bfa" font-size="10" text-anchor="middle">σy (from weld type)</text>
            
#             <path d="M 280 285 L 280 310" stroke="#64748b" stroke-width="2" marker-end="url(#arr4)"/>
            
#             <rect x="210" y="310" width="140" height="45" rx="6" fill="#10b981"/>
#             <text x="280" y="330" fill="white" font-size="11" text-anchor="middle" font-weight="bold">Lr = σ_ref / σy</text>
#             <text x="280" y="347" fill="rgba(255,255,255,0.7)" font-size="10" text-anchor="middle">= {lr:.3f}</text>
            
#             <!-- Right: FAD Diagram -->
#             <text x="620" y="105" fill="#94a3b8" font-size="12" font-weight="bold">FAD CURVE CHECK</text>
            
#             <!-- FAD plot area -->
#             <rect x="420" y="115" width="280" height="200" fill="#0f172a" stroke="#475569" rx="5"/>
            
#             <!-- Grid -->
#             <line x1="420" y1="165" x2="700" y2="165" stroke="#334155" stroke-width="0.5"/>
#             <line x1="420" y1="215" x2="700" y2="215" stroke="#334155" stroke-width="0.5"/>
#             <line x1="420" y1="265" x2="700" y2="265" stroke="#334155" stroke-width="0.5"/>
#             <line x1="490" y1="115" x2="490" y2="315" stroke="#334155" stroke-width="0.5"/>
#             <line x1="560" y1="115" x2="560" y2="315" stroke="#334155" stroke-width="0.5"/>
#             <line x1="630" y1="115" x2="630" y2="315" stroke="#334155" stroke-width="0.5"/>
            
#             <!-- Axes -->
#             <line x1="420" y1="315" x2="700" y2="315" stroke="#64748b" stroke-width="2"/>
#             <line x1="420" y1="315" x2="420" y2="115" stroke="#64748b" stroke-width="2"/>
            
#             <!-- Axis labels -->
#             <text x="560" y="340" fill="#94a3b8" font-size="11" text-anchor="middle">Lr</text>
#             <text x="405" y="215" fill="#94a3b8" font-size="11" text-anchor="middle" transform="rotate(-90 405 215)">Kr</text>
            
#             <!-- Tick labels -->
#             <text x="420" y="330" fill="#64748b" font-size="9" text-anchor="middle">0</text>
#             <text x="490" y="330" fill="#64748b" font-size="9" text-anchor="middle">0.3</text>
#             <text x="560" y="330" fill="#64748b" font-size="9" text-anchor="middle">0.6</text>
#             <text x="630" y="330" fill="#64748b" font-size="9" text-anchor="middle">0.9</text>
#             <text x="700" y="330" fill="#64748b" font-size="9" text-anchor="middle">1.2</text>
            
#             <text x="412" y="315" fill="#64748b" font-size="9" text-anchor="end">0</text>
#             <text x="412" y="265" fill="#64748b" font-size="9" text-anchor="end">0.25</text>
#             <text x="412" y="215" fill="#64748b" font-size="9" text-anchor="end">0.5</text>
#             <text x="412" y="165" fill="#64748b" font-size="9" text-anchor="end">0.75</text>
#             <text x="412" y="120" fill="#64748b" font-size="9" text-anchor="end">1.0</text>
            
#             <!-- Safe region fill -->
#             <path d="M420 125 Q480 130 530 160 Q580 200 620 260 Q650 300 670 315 L420 315 Z" 
#                   fill="#10b98130"/>
            
#             <!-- FAD curve -->
#             <path d="M420 125 Q480 130 530 160 Q580 200 620 260 Q650 300 670 315" 
#                   fill="none" stroke="#10b981" stroke-width="3"/>
            
#             <!-- Lr_max line -->
#             <line x1="670" y1="115" x2="670" y2="315" stroke="#f59e0b" stroke-width="2" stroke-dasharray="5"/>
#             <text x="680" y="130" fill="#f59e0b" font-size="9">Lr_max</text>
            
#             <!-- Assessment point -->
#             {self._get_fad_point_svg(kr, lr, 420, 315, 280, 200)}
            
#             <!-- Safe label -->
#             <text x="480" y="280" fill="#10b981" font-size="14" font-weight="bold">SAFE</text>
            
#             <!-- Legend/Decision -->
#             <rect x="720" y="115" width="170" height="90" rx="5" fill="#1e293b" stroke="#475569"/>
#             <text x="805" y="135" fill="#94a3b8" font-size="10" text-anchor="middle" font-weight="bold">DECISION</text>
            
#             <text x="735" y="155" fill="#e2e8f0" font-size="9">Point: ({lr:.2f}, {kr:.2f})</text>
#             <text x="735" y="175" fill="#e2e8f0" font-size="9">f(Lr) = curve value</text>
#             <text x="735" y="195" fill="#22c55e" font-size="9">Kr ≤ f(Lr)? -> SAFE</text>
            
#             <!-- Formula box -->
#             <rect x="720" y="215" width="170" height="100" rx="5" fill="#1e293b" stroke="#10b981"/>
#             <text x="805" y="235" fill="#34d399" font-size="9" text-anchor="middle" font-weight="bold">FAD Curve Equation</text>
#             <text x="805" y="255" fill="#e2e8f0" font-size="8" text-anchor="middle">f(Lr) = (1 + 0.5·Lr²)^(-0.5)</text>
#             <text x="805" y="272" fill="#e2e8f0" font-size="8" text-anchor="middle">× [0.3 + 0.7·exp(-μ·Lr⁶)]</text>
#             <text x="805" y="292" fill="#64748b" font-size="8" text-anchor="middle">μ = min(0.001·E/σy, 0.6)</text>
#         </svg>
#         '''
        
#         ui.html(svg)
    
#     def _get_fad_point_svg(self, kr: float, lr: float, x0: int, y0: int, width: int, height: int) -> str:
#         """Generate SVG for FAD assessment point."""
#         # Convert to pixel coordinates
#         px = x0 + min(lr / 1.2, 1.0) * width
#         py = y0 - min(kr, 1.0) * height
        
#         # Determine if safe (simplified check)
#         is_safe = kr < 0.8 and lr < 1.0  # Simplified
#         color = '#22c55e' if is_safe else '#ef4444'
        
#         return f'''
#             <!-- Dashed lines to point -->
#             <line x1="{x0}" y1="{py}" x2="{px}" y2="{py}" stroke="{color}" stroke-width="1" stroke-dasharray="4"/>
#             <line x1="{px}" y1="{y0}" x2="{px}" y2="{py}" stroke="{color}" stroke-width="1" stroke-dasharray="4"/>
            
#             <!-- Point -->
#             <circle cx="{px}" cy="{py}" r="8" fill="{color}" stroke="white" stroke-width="2"/>
            
#             <!-- Label -->
#             <rect x="{px + 10}" y="{py - 20}" width="60" height="20" rx="3" fill="{color}"/>
#             <text x="{px + 40}" y="{py - 6}" fill="white" font-size="9" text-anchor="middle">({lr:.2f}, {kr:.2f})</text>
#         '''
    
#     # ===========================================================================
#     # LEVEL 2: CRACK GROWTH VIEW
#     # ===========================================================================
    
#     def _render_crack_growth_view(self):
#         """Render the crack growth details."""
#         session = getattr(self._state, 'session', None)
#         env = self._get_enum_value(session, 'environment') if session else 'MARINE'
#         cp = self._get_enum_value(session, 'cathodic_protection') if session else '-850'
#         in_weld = getattr(session, 'in_weld', True) if session else True
        
#         svg = f'''
#         <svg viewBox="0 0 900 400" style="width: 100%; height: auto; min-height: 360px;" xmlns="http://www.w3.org/2000/svg">
#             <defs>
#                 <marker id="arr5" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#64748b"/>
#                 </marker>
#                 <linearGradient id="stage1Grad" x1="0%" y1="0%" x2="100%" y2="0%">
#                     <stop offset="0%" stop-color="#f59e0b"/>
#                     <stop offset="100%" stop-color="#ea580c"/>
#                 </linearGradient>
#                 <linearGradient id="stage2Grad" x1="0%" y1="0%" x2="100%" y2="0%">
#                     <stop offset="0%" stop-color="#ea580c"/>
#                     <stop offset="100%" stop-color="#dc2626"/>
#                 </linearGradient>
#             </defs>
            
#             <!-- Background -->
#             <pattern id="grid6" width="20" height="20" patternUnits="userSpaceOnUse">
#                 <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5"/>
#             </pattern>
#             <rect width="100%" height="100%" fill="url(#grid6)"/>
            
#             <!-- Title -->
#             <text x="450" y="25" fill="#fbbf24" font-size="16" font-weight="bold" text-anchor="middle">
#                 Crack Growth: Paris Law (Two-Stage)
#             </text>
            
#             <!-- Main formula -->
#             <rect x="300" y="40" width="300" height="40" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="2"/>
#             <text x="450" y="67" fill="#fbbf24" font-size="14" text-anchor="middle" font-weight="bold">
#                 da/dN = C · ΔK^m
#             </text>
            
#             <!-- Environment branch -->
#             <text x="100" y="105" fill="#94a3b8" font-size="12" font-weight="bold">ENVIRONMENT BRANCH</text>
            
#             <!-- Your selection highlighted -->
#             <rect x="30" y="115" width="200" height="55" rx="6" fill="#f59e0b"/>
#             <text x="130" y="135" fill="white" font-size="10" text-anchor="middle" font-weight="bold">YOUR SELECTION:</text>
#             <text x="130" y="155" fill="white" font-size="12" text-anchor="middle">{env} / {cp if env == 'MARINE' else 'N/A'}</text>
#             <text x="130" y="165" fill="rgba(255,255,255,0.7)" font-size="9" text-anchor="middle">{'In weld' if in_weld else 'Parent'}</text>
            
#             <!-- Environment options tree -->
#             <rect x="30" y="180" width="90" height="35" rx="4" fill="{'#3b82f6' if env == 'AIR' else '#1e293b'}" stroke="#475569"/>
#             <text x="75" y="202" fill="{'white' if env == 'AIR' else '#94a3b8'}" font-size="10" text-anchor="middle">AIR</text>
            
#             <rect x="130" y="180" width="90" height="35" rx="4" fill="{'#06b6d4' if env == 'MARINE' else '#1e293b'}" stroke="#475569"/>
#             <text x="175" y="202" fill="{'white' if env == 'MARINE' else '#94a3b8'}" font-size="10" text-anchor="middle">MARINE</text>
            
#             <!-- Marine sub-options -->
#             <line x1="175" y1="215" x2="175" y2="230" stroke="#64748b" stroke-width="1"/>
            
#             <rect x="30" y="230" width="65" height="30" rx="3" fill="{'#22d3d1' if cp == 'FREE' else '#1e293b'}" stroke="#475569"/>
#             <text x="62" y="250" fill="{'white' if cp == 'FREE' else '#64748b'}" font-size="8" text-anchor="middle">FREE</text>
            
#             <rect x="100" y="230" width="65" height="30" rx="3" fill="{'#22d3d1' if cp == '-850' else '#1e293b'}" stroke="#475569"/>
#             <text x="132" y="250" fill="{'white' if cp == '-850' else '#64748b'}" font-size="8" text-anchor="middle">-850mV</text>
            
#             <rect x="170" y="230" width="65" height="30" rx="3" fill="{'#22d3d1' if cp == '-1100' else '#1e293b'}" stroke="#475569"/>
#             <text x="202" y="250" fill="{'white' if cp == '-1100' else '#64748b'}" font-size="8" text-anchor="middle">-1100mV</text>
            
#             <!-- In-weld / Parent -->
#             <line x1="130" y1="260" x2="130" y2="280" stroke="#64748b" stroke-width="1"/>
            
#             <rect x="50" y="280" width="70" height="25" rx="3" fill="{'#a78bfa' if in_weld else '#1e293b'}" stroke="#475569"/>
#             <text x="85" y="297" fill="{'white' if in_weld else '#64748b'}" font-size="8" text-anchor="middle">In weld</text>
            
#             <rect x="130" y="280" width="70" height="25" rx="3" fill="{'#a78bfa' if not in_weld else '#1e293b'}" stroke="#475569"/>
#             <text x="165" y="297" fill="{'white' if not in_weld else '#64748b'}" font-size="8" text-anchor="middle">Parent</text>
            
#             <!-- Arrow to constants -->
#             <path d="M 235 200 L 280 200" stroke="#64748b" stroke-width="2" marker-end="url(#arr5)"/>
            
#             <!-- Constants from Table 8.1 -->
#             <text x="400" y="105" fill="#94a3b8" font-size="12" font-weight="bold">PARIS CONSTANTS (Table 8.1)</text>
            
#             <rect x="280" y="115" width="240" height="160" rx="8" fill="#1e293b" stroke="#f59e0b"/>
            
#             <!-- Two stages -->
#             <rect x="290" y="125" width="110" height="65" rx="5" fill="url(#stage1Grad)"/>
#             <text x="345" y="145" fill="white" font-size="10" text-anchor="middle" font-weight="bold">STAGE 1</text>
#             <text x="345" y="162" fill="rgba(255,255,255,0.8)" font-size="9" text-anchor="middle">ΔK &lt; ΔK_tr</text>
#             <text x="345" y="180" fill="white" font-size="9" text-anchor="middle">C₁, m₁</text>
            
#             <rect x="405" y="125" width="110" height="65" rx="5" fill="url(#stage2Grad)"/>
#             <text x="460" y="145" fill="white" font-size="10" text-anchor="middle" font-weight="bold">STAGE 2</text>
#             <text x="460" y="162" fill="rgba(255,255,255,0.8)" font-size="9" text-anchor="middle">ΔK ≥ ΔK_tr</text>
#             <text x="460" y="180" fill="white" font-size="9" text-anchor="middle">C₂, m₂</text>
            
#             <!-- Threshold -->
#             <rect x="290" y="200" width="225" height="30" rx="4" fill="#475569"/>
#             <text x="402" y="220" fill="#e2e8f0" font-size="10" text-anchor="middle">
#                 ΔK_th (threshold) | ΔK_tr (transition)
#             </text>
            
#             <!-- Note: units -->
#             <text x="402" y="258" fill="#64748b" font-size="9" text-anchor="middle">
#                 ! All K values in MPa√mm (not MPa√m!)
#             </text>
            
#             <!-- Paris curve diagram -->
#             <text x="700" y="105" fill="#94a3b8" font-size="12" font-weight="bold">PARIS CURVE</text>
            
#             <rect x="560" y="115" width="320" height="200" rx="8" fill="#0f172a" stroke="#475569"/>
            
#             <!-- Log-log axes -->
#             <line x1="600" y1="295" x2="850" y2="295" stroke="#64748b" stroke-width="2"/>
#             <line x1="600" y1="295" x2="600" y2="135" stroke="#64748b" stroke-width="2"/>
            
#             <text x="725" y="310" fill="#94a3b8" font-size="10" text-anchor="middle">log(ΔK)</text>
#             <text x="575" y="215" fill="#94a3b8" font-size="10" text-anchor="middle" transform="rotate(-90 575 215)">log(da/dN)</text>
            
#             <!-- Threshold region -->
#             <rect x="600" y="270" width="50" height="25" fill="#47556950"/>
#             <text x="625" y="285" fill="#64748b" font-size="7" text-anchor="middle">No growth</text>
            
#             <!-- Threshold line -->
#             <line x1="650" y1="295" x2="650" y2="270" stroke="#64748b" stroke-width="1" stroke-dasharray="3"/>
#             <text x="650" y="260" fill="#64748b" font-size="8" text-anchor="middle">ΔK_th</text>
            
#             <!-- Transition line -->
#             <line x1="730" y1="295" x2="730" y2="180" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3"/>
#             <text x="730" y="170" fill="#f59e0b" font-size="8" text-anchor="middle">ΔK_tr</text>
            
#             <!-- Stage 1 line (steeper) -->
#             <line x1="650" y1="270" x2="730" y2="200" stroke="#f59e0b" stroke-width="3"/>
#             <text x="680" y="225" fill="#f59e0b" font-size="9">Stage 1</text>
#             <text x="680" y="238" fill="#94a3b8" font-size="8">m₁ ≈ 5.1</text>
            
#             <!-- Stage 2 line (shallower) -->
#             <line x1="730" y1="200" x2="840" y2="155" stroke="#ea580c" stroke-width="3"/>
#             <text x="785" y="165" fill="#ea580c" font-size="9">Stage 2</text>
#             <text x="785" y="178" fill="#94a3b8" font-size="8">m₂ ≈ 2.9</text>
            
#             <!-- Growth calculation -->
#             <text x="150" y="330" fill="#94a3b8" font-size="12" font-weight="bold">GROWTH CALCULATION</text>
            
#             <rect x="30" y="340" width="350" height="50" rx="6" fill="#1e293b" stroke="#f59e0b"/>
#             <text x="205" y="362" fill="#fbbf24" font-size="11" text-anchor="middle">
#                 Δa = (da/dN) × N_cycles  ->  a_new = a + Δa
#             </text>
#             <text x="205" y="380" fill="#64748b" font-size="9" text-anchor="middle">
#                 Similarly for Δc at the c-tip
#             </text>
            
#             <!-- Embedded special case -->
#             <rect x="400" y="340" width="200" height="50" rx="6" fill="#1e293b" stroke="#a78bfa" stroke-dasharray="4"/>
#             <text x="500" y="358" fill="#a78bfa" font-size="10" text-anchor="middle" font-weight="bold">EMBEDDED SPECIAL:</text>
#             <text x="500" y="378" fill="#a78bfa" font-size="9" text-anchor="middle">Δa_total = 2×Δa, Δp = -Δa</text>
#         </svg>
#         '''
        
#         ui.html(svg)
    
#     # ===========================================================================
#     # LEVEL 1: OUTPUTS VIEW
#     # ===========================================================================
    
#     def _render_outputs_view(self):
#         """Render the outputs/results view."""
#         result = getattr(self._state, 'analysis', None)
#         session = getattr(self._state, 'session', None)
        
#         # Get values
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         failure_mode = getattr(result, 'failure_mode', None) if result else None
#         fm_str = failure_mode.value if failure_mode and hasattr(failure_mode, 'value') else str(failure_mode) if failure_mode else 'PENDING'
        
#         final_a = getattr(result, 'final_a_mm', None) if result else None
#         final_2c = getattr(result, 'final_2c_mm', None) if result else None
#         final_kr = getattr(result, 'final_Kr', None) if result else None
#         final_lr = getattr(result, 'final_Lr', None) if result else None
        
#         # Initial values
#         initial_a = None
#         initial_2c = None
#         wall_mm = None
#         if session:
#             if hasattr(session, 'initial_crack_depth_in') and session.initial_crack_depth_in:
#                 initial_a = session.initial_crack_depth_in * 25.4
#             if hasattr(session, 'initial_crack_length_in') and session.initial_crack_length_in:
#                 initial_2c = session.initial_crack_length_in * 25.4
#             if hasattr(session, 'wall_thickness_in') and session.wall_thickness_in:
#                 wall_mm = session.wall_thickness_in * 25.4
        
#         # Calculate growth
#         a_growth = ((final_a - initial_a) / initial_a * 100) if (final_a and initial_a and initial_a > 0) else None
#         a_over_B = (final_a / wall_mm * 100) if (final_a and wall_mm and wall_mm > 0) else None
        
#         with ui.row().classes('w-full gap-6'):
#             # Left: Big result card
#             with ui.card().classes('flex-1 info-card p-6'):
#                 with ui.column().classes('items-center gap-4'):
#                     ui.icon('emoji_events', size='xl').classes('text-amber-400')
                    
#                     if life is not None:
#                         ui.label(f'{life:.1f}').classes('text-6xl font-bold text-white')
#                         ui.label('years remaining life').classes('text-slate-400')
#                     else:
#                         ui.label('--').classes('text-6xl font-bold text-slate-600')
#                         ui.label('Run analysis to see results').classes('text-slate-500')
                    
#                     ui.separator().classes('w-full my-4')
                    
#                     # Failure mode
#                     fm_colors = {
#                         'FAD_EXCEEDED': ('#ef4444', 'FAD Exceeded', 'Unstable fracture/collapse'),
#                         'CRACK_THROUGH': ('#f59e0b', 'Through-Wall', 'Crack penetrated wall'),
#                         'GEOMETRY_LIMIT': ('#64748b', 'Geometry Limit', 'BS7910 validity exceeded'),
#                         'STABLE': ('#22c55e', 'Stable', 'Survived 60 years!'),
#                         'MAX_YEARS': ('#22c55e', 'Max Years', 'Reached design life'),
#                     }
                    
#                     color, label, desc = fm_colors.get(fm_str, ('#64748b', fm_str, 'Unknown'))
                    
#                     with ui.row().classes('items-center gap-3'):
#                         ui.element('div').classes('w-4 h-4 rounded-full').style(f'background: {color}')
#                         ui.label(label).classes('text-xl font-bold').style(f'color: {color}')
#                     ui.label(desc).classes('text-slate-400 text-sm')
            
#             # Right: Details
#             with ui.column().classes('flex-1 gap-4'):
#                 # Crack evolution
#                 with ui.card().classes('info-card p-4'):
#                     with ui.row().classes('items-center gap-2 mb-3'):
#                         ui.icon('trending_up', size='sm').classes('text-amber-400')
#                         ui.label('Crack Evolution').classes('font-bold text-white')
                    
#                     with ui.row().classes('gap-8'):
#                         with ui.column().classes('gap-1'):
#                             ui.label('Initial').classes('text-slate-500 text-xs uppercase')
#                             if initial_a and initial_2c:
#                                 ui.label(f'a = {initial_a:.2f} mm').classes('text-slate-300')
#                                 ui.label(f'2c = {initial_2c:.2f} mm').classes('text-slate-300')
#                             else:
#                                 ui.label('--').classes('text-slate-500')
                        
#                         ui.icon('arrow_forward', size='md').classes('text-amber-500 self-center')
                        
#                         with ui.column().classes('gap-1'):
#                             ui.label('Final').classes('text-slate-500 text-xs uppercase')
#                             if final_a and final_2c:
#                                 ui.label(f'a = {final_a:.2f} mm').classes('text-amber-300 font-bold')
#                                 ui.label(f'2c = {final_2c:.2f} mm').classes('text-amber-300 font-bold')
#                             else:
#                                 ui.label('--').classes('text-slate-500')
                    
#                     if a_growth:
#                         ui.separator().classes('my-3')
#                         with ui.row().classes('gap-4'):
#                             with ui.row().classes('items-center gap-2'):
#                                 ui.icon('expand', size='xs').classes('text-amber-400')
#                                 ui.label(f'+{a_growth:.0f}% depth growth').classes('text-amber-400 text-sm')
#                             if a_over_B:
#                                 with ui.row().classes('items-center gap-2'):
#                                     ui.icon('straighten', size='xs').classes('text-slate-400')
#                                     ui.label(f'{a_over_B:.1f}% of wall').classes('text-slate-400 text-sm')
                
#                 # Final FAD point
#                 with ui.card().classes('info-card p-4'):
#                     with ui.row().classes('items-center gap-2 mb-3'):
#                         ui.icon('gps_fixed', size='sm').classes('text-green-400')
#                         ui.label('Final FAD Point').classes('font-bold text-white')
                    
#                     with ui.row().classes('gap-8'):
#                         with ui.column().classes('items-center'):
#                             ui.label('Kr').classes('text-slate-500 text-xs')
#                             if final_kr is not None:
#                                 ui.label(f'{final_kr:.4f}').classes('text-xl font-bold text-white')
#                             else:
#                                 ui.label('--').classes('text-xl text-slate-500')
                        
#                         with ui.column().classes('items-center'):
#                             ui.label('Lr').classes('text-slate-500 text-xs')
#                             if final_lr is not None:
#                                 ui.label(f'{final_lr:.4f}').classes('text-xl font-bold text-white')
#                             else:
#                                 ui.label('--').classes('text-xl text-slate-500')
                    
#                     if 'FAD' in fm_str:
#                         ui.label('Point exceeded FAD curve boundary').classes('text-red-400 text-xs mt-2')
    
#     # ===========================================================================
#     # HELPER METHODS
#     # ===========================================================================
    
#     def _get_value(self, obj, attr: str, fmt: str = '{}') -> str:
#         """Get formatted value from object."""
#         if obj is None:
#             return '--'
#         val = getattr(obj, attr, None)
#         if val is None:
#             return '--'
#         try:
#             return fmt.format(val)
#         except:
#             return str(val)
    
#     def _get_enum_value(self, obj, attr: str) -> str:
#         """Get enum value as string."""
#         if obj is None:
#             return '--'
#         val = getattr(obj, attr, None)
#         if val is None:
#             return '--'
#         return val.value if hasattr(val, 'value') else str(val)
    
#     def _input_value(self, label: str, value: str, derived: bool = False):
#         """Create an input value row."""
#         with ui.row().classes('w-full justify-between items-center py-1'):
#             ui.label(label).classes('text-slate-400 text-sm')
#             if derived:
#                 with ui.row().classes('items-center gap-1'):
#                     ui.icon('arrow_forward', size='xs').classes('text-slate-600')
#                     ui.label(value).classes('text-slate-300 text-sm font-mono')
#             else:
#                 ui.label(value).classes('text-white text-sm font-semibold')
    
#     def update(self):
#         """Update the display with current state."""
#         self._render_current_view()






# """
# Zoomable Calculation Pipeline Flowchart.

# Full-tab view with:
# - Mouse wheel zoom
# - Click and drag to pan
# - White minimalistic cards
# - Proper sizing that fills available space
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# from enum import Enum

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState


# class CalculationPipelineFlowchart:
#     """Zoomable flowchart as a full tab view."""
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._container: Optional[ui.element] = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the UI with pan/zoom capability."""
#         # Add panzoom library and styles
#         ui.add_head_html('''
#         <script src="https://unpkg.com/panzoom@9.4.3/dist/panzoom.min.js"></script>
#         <style>
#             .pz-container {
#                 width: 100%;
#                 height: 100%;
#                 overflow: hidden;
#                 cursor: grab;
#                 background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
#                 position: relative;
#             }
#             .pz-container:active { cursor: grabbing; }
#             .pz-content {
#                 transform-origin: 0 0;
#                 padding: 24px;
#             }
#             .pz-controls {
#                 position: absolute;
#                 bottom: 16px;
#                 right: 16px;
#                 z-index: 100;
#                 display: flex;
#                 gap: 4px;
#                 background: white;
#                 padding: 6px;
#                 border-radius: 8px;
#                 box-shadow: 0 2px 12px rgba(0,0,0,0.15);
#             }
#             .pz-btn {
#                 width: 36px;
#                 height: 36px;
#                 border: 1px solid #e2e8f0;
#                 border-radius: 6px;
#                 background: white;
#                 cursor: pointer;
#                 display: flex;
#                 align-items: center;
#                 justify-content: center;
#                 font-size: 20px;
#                 color: #64748b;
#                 transition: all 0.15s;
#             }
#             .pz-btn:hover { background: #f1f5f9; color: #334155; }
#             .fcard {
#                 background: white;
#                 border: 1px solid #e2e8f0;
#                 border-radius: 10px;
#                 box-shadow: 0 1px 3px rgba(0,0,0,0.06);
#             }
#             .fcard-active {
#                 border: 2px solid #3b82f6;
#                 box-shadow: 0 0 0 4px rgba(59,130,246,0.1);
#             }
#             .fcard-header {
#                 border-bottom: 1px solid #f1f5f9;
#                 padding: 12px 16px;
#                 font-weight: 600;
#                 font-size: 13px;
#                 color: #334155;
#                 display: flex;
#                 align-items: center;
#                 gap: 8px;
#             }
#             .fcard-body { padding: 12px 16px; }
#             .opt-row {
#                 display: flex;
#                 align-items: center;
#                 justify-content: space-between;
#                 padding: 6px 10px;
#                 border-radius: 6px;
#                 margin-bottom: 4px;
#                 font-size: 12px;
#             }
#             .opt-active {
#                 background: #eff6ff;
#                 border: 1px solid #bfdbfe;
#                 color: #1d4ed8;
#                 font-weight: 600;
#             }
#             .opt-inactive {
#                 background: #f8fafc;
#                 color: #94a3b8;
#             }
#             .step-card {
#                 background: white;
#                 border-radius: 10px;
#                 padding: 14px 18px;
#                 min-width: 140px;
#                 cursor: pointer;
#                 transition: all 0.2s;
#                 box-shadow: 0 1px 3px rgba(0,0,0,0.08);
#             }
#             .step-card:hover {
#                 box-shadow: 0 4px 12px rgba(0,0,0,0.12);
#                 transform: translateY(-2px);
#             }
#             .diamond {
#                 width: 56px;
#                 height: 56px;
#                 background: white;
#                 border: 2px solid #fbbf24;
#                 transform: rotate(45deg);
#                 display: flex;
#                 align-items: center;
#                 justify-content: center;
#             }
#             .diamond-text {
#                 transform: rotate(-45deg);
#                 text-align: center;
#             }
#             .arrow-line {
#                 height: 2px;
#                 background: #cbd5e1;
#                 flex-shrink: 0;
#             }
#             .arrow-v {
#                 width: 2px;
#                 background: #cbd5e1;
#             }
#         </style>
#         ''')
        
#         # Main container - full height
#         with ui.element('div').classes('w-full h-full pz-container') as container:
#             # Content wrapper for panzoom
#             self._content = ui.element('div').classes('pz-content')
#             with self._content:
#                 self._render_flowchart()
            
#             # Zoom controls
#             with ui.element('div').classes('pz-controls'):
#                 ui.element('button').classes('pz-btn').props('id="pz-in"').text = '+'
#                 ui.element('button').classes('pz-btn').props('id="pz-out"').text = '−'
#                 ui.element('button').classes('pz-btn').props('id="pz-fit"').text = '⊡'
#                 ui.element('button').classes('pz-btn').props('id="pz-reset"').text = '↺'
            
#             # Initialize panzoom
#             ui.run_javascript('''
#                 setTimeout(() => {
#                     const content = document.querySelector('.pz-content');
#                     if (content && typeof panzoom !== 'undefined') {
#                         const pz = panzoom(content, {
#                             maxZoom: 2.5,
#                             minZoom: 0.4,
#                             initialZoom: 0.75,
#                             bounds: true,
#                             boundsPadding: 0.2
#                         });
                        
#                         document.getElementById('pz-in')?.addEventListener('click', () => pz.zoomIn());
#                         document.getElementById('pz-out')?.addEventListener('click', () => pz.zoomOut());
#                         document.getElementById('pz-reset')?.addEventListener('click', () => {
#                             pz.moveTo(0, 0);
#                             pz.zoomAbs(0, 0, 0.75);
#                         });
#                         document.getElementById('pz-fit')?.addEventListener('click', () => {
#                             pz.moveTo(0, 0);
#                             pz.zoomAbs(0, 0, 0.5);
#                         });
#                     }
#                 }, 300);
#             ''')
        
#         # Detail dialog
#         self._detail_dialog = ui.dialog().classes('max-w-4xl')
    
#     def _render_flowchart(self):
#         """Render the flowchart with white cards."""
#         session = getattr(self._state, 'session', None)
#         result = getattr(self._state, 'analysis', None)
#         histogram = getattr(self._state, 'histogram', None)
        
#         # Get values
#         crack_loc = self._get_enum(session, 'crack_location')
#         weld_type = self._get_enum(session, 'weld_type')
#         env = self._get_enum(session, 'environment')
#         cp = self._get_enum(session, 'cathodic_protection') if env == 'MARINE' else None
#         in_weld = getattr(session, 'in_weld', True) if session else True
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         fm = self._get_enum(result, 'failure_mode') if result else None
        
#         with ui.column().classes('gap-6').style('min-width: 1000px;'):
#             # ===============================================================
#             # INPUTS SECTION
#             # ===============================================================
#             self._section_label('INPUTS')
            
#             with ui.row().classes('gap-5 items-stretch'):
#                 # Geometry card
#                 self._input_card(
#                     'straighten', 'Geometry', '#3b82f6',
#                     [('EXTERNAL', 'M.7.3.4 + P.10.4'),
#                      ('INTERNAL', 'M.7.3.2 + P.10.2'),
#                      ('EMBEDDED', 'M.7.3.6 + P.10.6'),
#                      ('PLATE', 'M.4.1 + P.6.1'),
#                      ('EMB_PLATE', 'M.4.3 + P.6.3')],
#                     crack_loc
#                 )
                
#                 # Material card
#                 self._input_card(
#                     'category', 'Material', '#8b5cf6',
#                     [('Type A', 'σy=529 MPa, σu=691 MPa'),
#                      ('Type B', 'σy=555 MPa, σu=625 MPa')],
#                     f'Type {weld_type[0] if weld_type else ""}' if weld_type else None
#                 )
                
#                 # Environment card
#                 with ui.element('div').classes('fcard').style('width: 200px;'):
#                     with ui.element('div').classes('fcard-header'):
#                         ui.icon('water_drop', size='xs').classes('text-cyan-500')
#                         ui.label('Environment')
#                     with ui.element('div').classes('fcard-body'):
#                         # Main env
#                         for e in ['AIR', 'MARINE']:
#                             is_active = env == e
#                             with ui.element('div').classes(f'opt-row {"opt-active" if is_active else "opt-inactive"}'):
#                                 ui.label(e)
#                                 if is_active:
#                                     ui.icon('check', size='xs')
                        
#                         # CP options
#                         if env == 'MARINE':
#                             ui.label('CP Level').classes('text-xs text-slate-400 mt-3 mb-1')
#                             for c, lbl in [('FREE', 'Free corrosion'), ('-850', '-850mV CP'), ('-1100', '-1100mV CP')]:
#                                 is_active = cp and c in str(cp)
#                                 with ui.element('div').classes(f'opt-row {"opt-active" if is_active else "opt-inactive"}').style('padding: 4px 8px;'):
#                                     ui.label(lbl).classes('text-xs')
#                                     if is_active:
#                                         ui.icon('check', size='xs')
                            
#                             ui.label('Crack Location').classes('text-xs text-slate-400 mt-3 mb-1')
#                             with ui.row().classes('gap-2'):
#                                 ui.label('In-weld').classes(
#                                     f'text-xs px-2 py-1 rounded {"bg-purple-100 text-purple-700 font-medium" if in_weld else "bg-slate-100 text-slate-400"}'
#                                 )
#                                 ui.label('Parent').classes(
#                                     f'text-xs px-2 py-1 rounded {"bg-purple-100 text-purple-700 font-medium" if not in_weld else "bg-slate-100 text-slate-400"}'
#                                 )
                
#                 # Loading card
#                 with ui.element('div').classes('fcard').style('width: 160px;'):
#                     with ui.element('div').classes('fcard-header'):
#                         ui.icon('bar_chart', size='xs').classes('text-amber-500')
#                         ui.label('Loading')
#                     with ui.element('div').classes('fcard-body text-center'):
#                         cycles = f'{histogram.total_cycles:,.0f}' if histogram and hasattr(histogram, 'total_cycles') else '--'
#                         bins = str(histogram.num_bins) if histogram and hasattr(histogram, 'num_bins') else '--'
                        
#                         ui.label(cycles).classes('text-2xl font-bold text-amber-600')
#                         ui.label('cycles/year').classes('text-xs text-slate-400')
#                         ui.element('div').classes('h-3')
#                         ui.label(f'{bins} stress bins').classes('text-sm text-slate-500')
            
#             # Arrow
#             self._vertical_arrow('Determines equations & constants')
            
#             # ===============================================================
#             # DERIVED CONSTANTS
#             # ===============================================================
#             with ui.element('div').classes('fcard p-4'):
#                 self._section_label('DERIVED CONSTANTS', inline=True)
#                 with ui.row().classes('gap-8 mt-2'):
#                     self._derived_item('From Geometry', 'BS7910 Annex M, P equations', '#3b82f6')
#                     self._derived_item('From Material', 'σy, σu -> Lr_max = (σy+σu)/(2σy)', '#8b5cf6')
#                     self._derived_item('From Environment', 'Paris: C₁, m₁, C₂, m₂, ΔKth, ΔKtr', '#06b6d4')
#                     self._derived_item('Fixed Constants', 'km = 1.1, Pm0 = 0.8×σy', '#64748b')
            
#             # Arrow
#             self._vertical_arrow('Initialize year=0')
            
#             # ===============================================================
#             # MAIN LOOP
#             # ===============================================================
#             with ui.element('div').classes('fcard overflow-hidden'):
#                 # Header
#                 with ui.element('div').classes('bg-purple-600 px-5 py-3'):
#                     with ui.row().classes('items-center gap-3'):
#                         ui.icon('loop', size='sm').classes('text-white')
#                         ui.label('MAIN LOOP').classes('text-white font-bold')
#                         ui.label('for year = 0 -> 60:  for each (Δσ, N) in histogram:').classes('text-purple-200 text-sm')
                
#                 # Loop body
#                 with ui.element('div').classes('p-5'):
#                     with ui.row().classes('items-center gap-4'):
#                         # Start node
#                         with ui.element('div').classes('w-14 h-14 rounded-full bg-slate-100 border-2 border-slate-300 flex items-center justify-center'):
#                             with ui.column().classes('items-center'):
#                                 ui.label('START').classes('text-xs font-bold text-slate-500')
#                                 ui.label('a, c').classes('text-xs text-slate-400')
                        
#                         self._h_arrow()
                        
#                         # Step 1
#                         self._step_card('1', 'K Calculation', 'K = M·fw·kt·Mk·Mm·σ·√πa', '#8b5cf6', 'k')
                        
#                         self._h_arrow('K', '#8b5cf6')
                        
#                         # Step 2
#                         self._step_card('2', 'FAD Check', 'Kr = K/Kmat,  Lr = σref/σy', '#10b981', 'fad')
                        
#                         self._h_arrow()
                        
#                         # Decision
#                         with ui.column().classes('items-center'):
#                             with ui.element('div').classes('diamond'):
#                                 with ui.element('div').classes('diamond-text'):
#                                     ui.label('Safe?').classes('text-xs font-bold text-amber-700')
#                             with ui.row().classes('gap-6 mt-2'):
#                                 ui.label('YES ↓').classes('text-xs text-green-600 font-bold')
#                                 ui.label('NO ->').classes('text-xs text-red-600 font-bold')
                        
#                         # Fail exit
#                         with ui.element('div').classes('px-4 py-2 bg-red-500 rounded-lg text-white text-sm font-bold'):
#                             ui.label('EXIT')
                    
#                     # YES path
#                     with ui.row().classes('items-center gap-4 mt-4 ml-[480px]'):
#                         self._v_arrow_small()
                        
#                         # Step 3
#                         self._step_card('3', 'Crack Growth', 'da/dN = C·ΔK^m', '#f59e0b', 'growth')
                        
#                         self._h_arrow('Δa', '#f59e0b')
                        
#                         # Update
#                         with ui.element('div').classes('fcard p-3'):
#                             ui.label('Update').classes('text-sm font-bold text-slate-600')
#                             ui.label('a += Δa').classes('text-xs text-amber-600 font-mono')
#                             ui.label('c += Δc').classes('text-xs text-amber-600 font-mono')
                        
#                         self._h_arrow()
                        
#                         # Check
#                         with ui.element('div').classes('fcard p-3 border-red-200'):
#                             ui.label('Check Limits').classes('text-sm font-bold text-red-600')
#                             ui.label('a ≥ B?  a/c > 1?').classes('text-xs text-slate-500')
#                             ui.label('year > 60?').classes('text-xs text-slate-500')
                    
#                     # Loop back
#                     with ui.row().classes('items-center gap-2 mt-4 pt-4 border-t border-dashed border-slate-200'):
#                         ui.icon('subdirectory_arrow_left', size='sm').classes('text-green-500 ml-[750px]')
#                         ui.label('Continue to next stress bin / year').classes('text-sm text-green-600')
            
#             # Arrow
#             self._vertical_arrow('On termination condition')
            
#             # ===============================================================
#             # RESULTS
#             # ===============================================================
#             self._section_label('RESULTS')
            
#             with ui.row().classes('gap-5'):
#                 # Life
#                 life_color = '#22c55e' if life and life > 20 else '#f59e0b' if life and life > 5 else '#ef4444' if life else '#94a3b8'
#                 with ui.element('div').classes('fcard p-5 text-center').style(f'width: 160px; border-left: 4px solid {life_color};'):
#                     ui.label('Remaining Life').classes('text-xs text-slate-400 mb-2')
#                     ui.label(f'{life:.1f}' if life else '--').classes('text-4xl font-bold').style(f'color: {life_color};')
#                     ui.label('years').classes('text-sm text-slate-400')
                
#                 # Failure mode
#                 fm_colors = {
#                     'FAD_EXCEEDED': '#ef4444', 'CRACK_THROUGH': '#f59e0b',
#                     'GEOMETRY_LIMIT': '#64748b', 'STABLE': '#22c55e', 'MAX_YEARS': '#22c55e'
#                 }
#                 fm_color = fm_colors.get(fm, '#94a3b8') if fm else '#94a3b8'
#                 with ui.element('div').classes('fcard p-5').style(f'width: 220px; border-left: 4px solid {fm_color};'):
#                     ui.label('Termination Mode').classes('text-xs text-slate-400 mb-2')
#                     ui.label(fm.replace('_', ' ') if fm else 'Pending').classes('text-lg font-bold mb-3').style(f'color: {fm_color};')
                    
#                     for mode, cond in [('FAD_EXCEEDED', 'Kr > f(Lr)'), ('CRACK_THROUGH', 'a ≥ B'),
#                                       ('GEOMETRY_LIMIT', 'validity'), ('STABLE', '60 years')]:
#                         is_active = fm and mode in fm
#                         with ui.row().classes('items-center gap-2 mb-1'):
#                             ui.label('●' if is_active else '○').classes('text-xs').style(
#                                 f'color: {fm_colors[mode] if is_active else "#cbd5e1"};'
#                             )
#                             ui.label(mode.replace('_', ' ')).classes(
#                                 f'text-xs {"font-semibold" if is_active else "text-slate-400"}'
#                             ).style(f'color: {fm_colors[mode] if is_active else ""};')
                
#                 # Final state
#                 final_a = getattr(result, 'final_a_mm', None) if result else None
#                 final_2c = getattr(result, 'final_2c_mm', None) if result else None
#                 final_kr = getattr(result, 'final_Kr', None) if result else None
#                 final_lr = getattr(result, 'final_Lr', None) if result else None
                
#                 with ui.element('div').classes('fcard p-5').style('width: 180px;'):
#                     ui.label('Final Crack State').classes('text-xs text-slate-400 mb-3')
                    
#                     for label, val, unit in [
#                         ('a', f'{final_a:.2f}' if final_a else '--', 'mm'),
#                         ('2c', f'{final_2c:.2f}' if final_2c else '--', 'mm'),
#                         ('Kr', f'{final_kr:.4f}' if final_kr is not None else '--', ''),
#                         ('Lr', f'{final_lr:.4f}' if final_lr is not None else '--', ''),
#                     ]:
#                         with ui.row().classes('justify-between items-center mb-1'):
#                             ui.label(label).classes('text-xs text-slate-400')
#                             ui.label(f'{val} {unit}'.strip()).classes('text-sm font-mono text-slate-700')
    
#     def _section_label(self, text: str, inline: bool = False):
#         """Section label."""
#         ui.label(text).classes(
#             f'text-xs font-bold text-slate-400 tracking-widest {"" if inline else "mb-2"}'
#         )
    
#     def _input_card(self, icon: str, title: str, color: str, options: list, active_value: str):
#         """Input card with options."""
#         with ui.element('div').classes('fcard').style('width: 180px;'):
#             with ui.element('div').classes('fcard-header'):
#                 ui.icon(icon, size='xs').style(f'color: {color};')
#                 ui.label(title)
#             with ui.element('div').classes('fcard-body'):
#                 for opt, sub in options:
#                     is_active = active_value and opt in active_value.upper()
#                     with ui.element('div').classes(f'opt-row {"opt-active" if is_active else "opt-inactive"}'):
#                         with ui.column().classes('gap-0'):
#                             ui.label(opt).classes('text-xs')
#                             ui.label(sub).classes('text-xs opacity-60')
#                         if is_active:
#                             ui.icon('check', size='xs')
    
#     def _derived_item(self, label: str, value: str, color: str):
#         """Derived constant item."""
#         with ui.column().classes('gap-1'):
#             ui.label(label).classes('text-xs text-slate-400')
#             ui.label(value).classes('text-sm').style(f'color: {color};')
    
#     def _vertical_arrow(self, label: str = None):
#         """Vertical arrow with label."""
#         with ui.column().classes('items-center py-3'):
#             ui.element('div').classes('arrow-v').style('height: 16px;')
#             if label:
#                 ui.label(label).classes('text-xs text-slate-400 py-1')
#                 ui.element('div').classes('arrow-v').style('height: 16px;')
#             ui.icon('arrow_drop_down', size='sm').classes('text-slate-400 -mt-2')
    
#     def _h_arrow(self, label: str = None, color: str = '#cbd5e1'):
#         """Horizontal arrow."""
#         with ui.column().classes('items-center'):
#             if label:
#                 ui.label(label).classes('text-xs font-medium mb-1').style(f'color: {color};')
#             with ui.row().classes('items-center'):
#                 ui.element('div').classes('arrow-line').style('width: 30px;')
#                 ui.icon('arrow_forward', size='xs').classes('text-slate-400 -ml-1')
    
#     def _v_arrow_small(self):
#         """Small vertical arrow."""
#         with ui.column().classes('items-center'):
#             ui.element('div').classes('arrow-v').style('height: 20px;')
#             ui.icon('arrow_drop_down', size='xs').classes('text-slate-400 -mt-1')
    
#     def _step_card(self, num: str, title: str, formula: str, color: str, detail_type: str):
#         """Clickable step card."""
#         with ui.element('div').classes('step-card').style(
#             f'border-left: 4px solid {color};'
#         ).on('click', lambda t=detail_type: self._show_detail(t)):
#             with ui.row().classes('items-center gap-2 mb-2'):
#                 with ui.element('div').classes('w-6 h-6 rounded-full flex items-center justify-center').style(f'background: {color};'):
#                     ui.label(num).classes('text-white text-xs font-bold')
#                 ui.label(title).classes('text-sm font-semibold text-slate-700')
#             ui.label(formula).classes('text-xs text-slate-500 font-mono')
#             ui.label('Click for details ->').classes('text-xs text-blue-400 mt-2')
    
#     def _show_detail(self, detail_type: str):
#         """Show detail popup."""
#         self._detail_dialog.clear()
        
#         colors = {'k': '#8b5cf6', 'fad': '#10b981', 'growth': '#f59e0b'}
#         titles = {'k': '① K Calculation', 'fad': '② FAD Check', 'growth': '③ Crack Growth'}
        
#         color = colors.get(detail_type, '#64748b')
#         title = titles.get(detail_type, 'Detail')
        
#         with self._detail_dialog:
#             with ui.card().classes('w-full max-w-3xl p-0 overflow-hidden'):
#                 with ui.element('div').classes('px-6 py-4').style(f'background: {color};'):
#                     with ui.row().classes('items-center justify-between'):
#                         ui.label(title).classes('text-white font-bold text-lg')
#                         ui.button(icon='close', on_click=self._detail_dialog.close).props('flat round').classes('text-white')
                
#                 with ui.element('div').classes('p-6'):
#                     if detail_type == 'k':
#                         self._detail_k()
#                     elif detail_type == 'fad':
#                         self._detail_fad()
#                     elif detail_type == 'growth':
#                         self._detail_growth()
        
#         self._detail_dialog.open()
    
#     def _detail_k(self):
#         """K calculation detail."""
#         session = getattr(self._state, 'session', None)
#         crack_loc = self._get_enum(session, 'crack_location')
        
#         with ui.element('div').classes('bg-purple-50 rounded-lg p-4 mb-4'):
#             ui.label('K = M · fw · kt · Mk · km · Mm · Pm · √(πa)').classes(
#                 'text-xl font-bold text-purple-800 text-center font-serif italic'
#             )
        
#         with ui.row().classes('gap-6'):
#             with ui.column().classes('w-52'):
#                 ui.label('Crack Location -> Equations').classes('text-sm font-bold text-slate-600 mb-3')
                
#                 for loc, eq, note in [
#                     ('EXTERNAL', 'M.7.3.4 + P.10.4', None),
#                     ('INTERNAL', 'M.7.3.2 + P.10.2', 'table lookup, fw=1'),
#                     ('EMBEDDED', 'M.7.3.6 + P.10.6', 'a÷2, Mk=1, 2× growth'),
#                     ('PLATE', 'M.4.1 + P.6.1', None),
#                     ('EMB_PLATE', 'M.4.3 + P.6.3', None),
#                 ]:
#                     is_active = crack_loc and loc in crack_loc.upper()
#                     with ui.element('div').classes(
#                         f'p-2 rounded-lg mb-2 {"bg-purple-100 border border-purple-300" if is_active else "bg-slate-50"}'
#                     ):
#                         with ui.row().classes('justify-between'):
#                             ui.label(loc).classes(f'text-sm {"font-bold text-purple-700" if is_active else "text-slate-500"}')
#                             if is_active:
#                                 ui.icon('check', size='xs').classes('text-purple-500')
#                         ui.label(eq).classes('text-xs text-slate-400')
#                         if note and is_active:
#                             ui.label(f'! {note}').classes('text-xs text-amber-600 mt-1')
            
#             with ui.column().classes('flex-1'):
#                 ui.label('Factors').classes('text-sm font-bold text-slate-600 mb-3')
#                 with ui.row().classes('gap-2 flex-wrap'):
#                     for sym, name, col in [
#                         ('Mm', 'Geometry', '#8b5cf6'), ('Mk', 'Weld Toe', '#7c3aed'),
#                         ('fw', 'Finite Width', '#3b82f6'), ('M', 'Bulging', '#2563eb'),
#                         ('kt', 'SCF', '#f59e0b'), ('km', '=1.1', '#64748b')
#                     ]:
#                         with ui.element('div').classes('p-3 rounded-lg w-24').style(f'background: {col}10; border-left: 3px solid {col};'):
#                             ui.label(sym).classes('text-lg font-bold').style(f'color: {col};')
#                             ui.label(name).classes('text-xs text-slate-500')
    
#     def _detail_fad(self):
#         """FAD detail."""
#         result = getattr(self._state, 'analysis', None)
#         kr = getattr(result, 'final_Kr', 0.35) if result else 0.35
#         lr = getattr(result, 'final_Lr', 0.55) if result else 0.55
        
#         with ui.element('div').classes('bg-amber-50 rounded-lg p-3 mb-4 border border-amber-200'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('warning', size='sm').classes('text-amber-600')
#                 ui.label('FAD uses STATIC loads: Pm0 = 0.8×σy (not fatigue Pm)').classes('text-amber-800 font-medium')
        
#         with ui.row().classes('gap-6'):
#             with ui.column().classes('gap-3'):
#                 with ui.element('div').classes('p-4 rounded-lg bg-purple-50 border border-purple-200'):
#                     ui.label('Kr = K / Kmat').classes('font-bold text-purple-700 font-serif italic')
#                     ui.label(f'= {kr:.4f}').classes('text-xl font-mono text-purple-800 mt-1')
                
#                 with ui.element('div').classes('p-4 rounded-lg bg-green-50 border border-green-200'):
#                     ui.label('Lr = σref / σy').classes('font-bold text-green-700 font-serif italic')
#                     ui.label(f'= {lr:.4f}').classes('text-xl font-mono text-green-800 mt-1')
            
#             with ui.column().classes('flex-1'):
#                 px, py = 80 + min(lr/1.2, 1)*280, 180 - min(kr, 1)*150
#                 is_safe = kr < 0.85 and lr < 1.0
#                 col = '#22c55e' if is_safe else '#ef4444'
                
#                 ui.html(f'''
#                 <svg viewBox="0 0 400 210" style="width:100%;max-width:400px;">
#                     <rect x="60" y="20" width="300" height="160" fill="white" stroke="#e2e8f0" rx="4"/>
#                     <path d="M80 30 Q140 35 180 60 Q240 100 280 140 Q320 170 340 180 L80 180 Z" fill="#dcfce7"/>
#                     <path d="M80 30 Q140 35 180 60 Q240 100 280 140 Q320 170 340 180" fill="none" stroke="#22c55e" stroke-width="2"/>
#                     <line x1="80" y1="180" x2="360" y2="180" stroke="#64748b" stroke-width="1.5"/>
#                     <line x1="80" y1="180" x2="80" y2="25" stroke="#64748b" stroke-width="1.5"/>
#                     <line x1="340" y1="25" x2="340" y2="180" stroke="#f59e0b" stroke-dasharray="4"/>
#                     <line x1="80" y1="{py}" x2="{px}" y2="{py}" stroke="{col}" stroke-dasharray="3"/>
#                     <line x1="{px}" y1="180" x2="{px}" y2="{py}" stroke="{col}" stroke-dasharray="3"/>
#                     <circle cx="{px}" cy="{py}" r="6" fill="{col}" stroke="white" stroke-width="2"/>
#                     <text x="220" y="200" fill="#64748b" font-size="11" text-anchor="middle">Lr</text>
#                     <text x="130" y="155" fill="#22c55e" font-size="14" font-weight="bold">SAFE</text>
#                 </svg>
#                 ''')
    
#     def _detail_growth(self):
#         """Growth detail."""
#         session = getattr(self._state, 'session', None)
#         env = self._get_enum(session, 'environment')
        
#         with ui.element('div').classes('bg-amber-50 rounded-lg p-4 mb-4'):
#             ui.label('da/dN = C · ΔK^m').classes('text-xl font-bold text-amber-800 text-center font-serif italic')
#             ui.label('Two-stage Paris Law (BS7910 Table 8.1)').classes('text-sm text-amber-600 text-center')
        
#         with ui.row().classes('gap-4'):
#             with ui.element('div').classes('p-4 rounded-lg bg-amber-100 flex-1'):
#                 ui.label('Stage 1').classes('font-bold text-amber-800')
#                 ui.label('ΔK < ΔKtr').classes('text-xs text-amber-600')
#                 ui.label('m₁ ≈ 5.1 (steep)').classes('text-sm text-amber-700 mt-2')
            
#             with ui.element('div').classes('p-4 rounded-lg bg-orange-100 flex-1'):
#                 ui.label('Stage 2').classes('font-bold text-orange-800')
#                 ui.label('ΔK ≥ ΔKtr').classes('text-xs text-orange-600')
#                 ui.label('m₂ ≈ 2.9 (shallow)').classes('text-sm text-orange-700 mt-2')
        
#         with ui.element('div').classes('mt-4 p-3 rounded-lg bg-slate-50 border-l-4 border-amber-500'):
#             ui.label('Δa = (da/dN) × N_cycles   ->   a_new = a + Δa').classes('font-mono text-sm text-slate-600')
        
#         with ui.element('div').classes('mt-2 p-2 rounded bg-amber-50 border border-amber-200'):
#             ui.label('! All K values in MPa√mm (not MPa√m!)').classes('text-xs text-amber-700')
    
#     def _get_enum(self, obj, attr: str) -> str:
#         """Get enum value."""
#         if obj is None:
#             return None
#         val = getattr(obj, attr, None)
#         if val is None:
#             return None
#         return val.value if hasattr(val, 'value') else str(val)
    
#     def update(self):
#         """Update display."""
#         pass


















# """
# Semantic Zoom Calculation Pipeline Flowchart.

# Blocks split into more detailed sub-blocks as you zoom in:
# - 60-100%: Overview blocks
# - 100-150%: Medium detail
# - 150%+: Full detail with all sub-steps
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui

# if TYPE_CHECKING:
#     from ...state import FatigueSingleState


# class CalculationPipelineFlowchart:
#     """Semantic zoom flowchart - blocks split into details on zoom."""
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the semantic zoom SVG."""
#         ui.add_head_html('''
#         <script src="https://unpkg.com/panzoom@9.4.3/dist/panzoom.min.js"></script>
#         <style>
#             .sz-wrap {
#                 width: 100%;
#                 height: 100%;
#                 overflow: hidden;
#                 background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
#                 position: relative;
#             }
#             .sz-svg { transform-origin: 0 0; }
#             .sz-ctrl {
#                 position: absolute;
#                 bottom: 12px;
#                 right: 12px;
#                 display: flex;
#                 gap: 4px;
#                 background: white;
#                 padding: 8px 12px;
#                 border-radius: 8px;
#                 box-shadow: 0 2px 12px rgba(0,0,0,0.15);
#                 z-index: 100;
#                 align-items: center;
#             }
#             .sz-btn {
#                 width: 32px;
#                 height: 32px;
#                 border: 1px solid #e2e8f0;
#                 border-radius: 6px;
#                 background: white;
#                 cursor: pointer;
#                 font-size: 18px;
#                 color: #64748b;
#             }
#             .sz-btn:hover { background: #f1f5f9; }
#             .sz-level {
#                 font-size: 13px;
#                 color: #334155;
#                 font-weight: 600;
#                 min-width: 50px;
#                 text-align: center;
#             }
#             .sz-hint {
#                 font-size: 11px;
#                 color: #94a3b8;
#                 margin-left: 8px;
#             }
            
#             /* Semantic zoom layers */
#             .zoom-1 { opacity: 1; }  /* Always visible */
#             .zoom-2 { opacity: 0; transition: opacity 0.3s; }  /* 120%+ */
#             .zoom-3 { opacity: 0; transition: opacity 0.3s; }  /* 180%+ */
            
#             .sz-svg.detail-1 .zoom-2 { opacity: 1; }
#             .sz-svg.detail-1 .zoom-1-only { opacity: 0; }
            
#             .sz-svg.detail-2 .zoom-2 { opacity: 1; }
#             .sz-svg.detail-2 .zoom-3 { opacity: 1; }
#             .sz-svg.detail-2 .zoom-1-only { opacity: 0; }
#             .sz-svg.detail-2 .zoom-2-only { opacity: 0; }
#         </style>
#         ''')
        
#         # Get state
#         session = getattr(self._state, 'session', None)
#         result = getattr(self._state, 'analysis', None)
#         histogram = getattr(self._state, 'histogram', None)
        
#         crack_loc = self._get_enum(session, 'crack_location') or ''
#         weld_type = self._get_enum(session, 'weld_type') or ''
#         env = self._get_enum(session, 'environment') or 'MARINE'
#         cp = self._get_enum(session, 'cathodic_protection') if env == 'MARINE' else None
#         in_weld = getattr(session, 'in_weld', True) if session else True
        
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         fm = self._get_enum(result, 'failure_mode') if result else None
#         final_kr = getattr(result, 'final_Kr', None) if result else None
#         final_lr = getattr(result, 'final_Lr', None) if result else None
        
#         cycles = f'{histogram.total_cycles:,.0f}' if histogram and hasattr(histogram, 'total_cycles') else '--'
#         bins = str(histogram.num_bins) if histogram and hasattr(histogram, 'num_bins') else '--'
        
#         svg = self._generate_svg(crack_loc, weld_type, env, cp, in_weld, life, fm, final_kr, final_lr, cycles, bins)
        
#         with ui.element('div').classes('w-full h-full sz-wrap'):
#             self._svg_el = ui.html(svg).classes('sz-svg')
            
#             with ui.element('div').classes('sz-ctrl'):
#                 ui.element('button').classes('sz-btn').props('id="sz-out"').text = '−'
#                 ui.element('span').classes('sz-level').props('id="sz-level"').text = '60%'
#                 ui.element('button').classes('sz-btn').props('id="sz-in"').text = '+'
#                 ui.element('button').classes('sz-btn').props('id="sz-reset"').text = '↺'
#                 ui.element('span').classes('sz-hint').props('id="sz-hint"').text = 'Zoom in for details'
            
#             ui.run_javascript('''
#                 setTimeout(() => {
#                     const svg = document.querySelector('.sz-svg');
#                     if (!svg || typeof panzoom === 'undefined') return;
                    
#                     const pz = panzoom(svg, {
#                         maxZoom: 4,
#                         minZoom: 0.4,
#                         initialZoom: 0.6,
#                         bounds: true,
#                         boundsPadding: 0.1
#                     });
                    
#                     const updateZoom = () => {
#                         const scale = pz.getTransform().scale;
#                         const pct = Math.round(scale * 100);
#                         document.getElementById('sz-level').textContent = pct + '%';
                        
#                         // Update hint
#                         const hint = document.getElementById('sz-hint');
#                         if (pct < 100) {
#                             hint.textContent = 'Zoom in for details';
#                         } else if (pct < 150) {
#                             hint.textContent = 'Zoom more for full detail';
#                         } else {
#                             hint.textContent = 'Full detail view';
#                         }
                        
#                         // Update semantic zoom classes
#                         svg.classList.remove('detail-1', 'detail-2');
#                         if (pct >= 180) {
#                             svg.classList.add('detail-2');
#                         } else if (pct >= 120) {
#                             svg.classList.add('detail-1');
#                         }
#                     };
                    
#                     pz.on('zoom', updateZoom);
#                     updateZoom();
                    
#                     document.getElementById('sz-in')?.addEventListener('click', () => pz.zoomIn());
#                     document.getElementById('sz-out')?.addEventListener('click', () => pz.zoomOut());
#                     document.getElementById('sz-reset')?.addEventListener('click', () => {
#                         pz.moveTo(0, 0);
#                         pz.zoomAbs(0, 0, 0.6);
#                     });
#                 }, 300);
#             ''')
    
#     def _generate_svg(self, crack_loc, weld_type, env, cp, in_weld, life, fm, final_kr, final_lr, cycles, bins) -> str:
#         """Generate SVG with semantic zoom layers."""
        
#         # Colors
#         BLUE, PURPLE, CYAN, AMBER = '#3b82f6', '#8b5cf6', '#06b6d4', '#f59e0b'
#         GREEN, RED, GRAY = '#22c55e', '#ef4444', '#64748b'
        
#         # Active states
#         geo_act = {k: k in crack_loc.upper() if crack_loc else False 
#                    for k in ['EXTERNAL', 'INTERNAL', 'EMBEDDED', 'PLATE']}
#         geo_act['EMB_PLATE'] = 'EMB_PLATE' in crack_loc.upper() if crack_loc else False
#         if geo_act['EMB_PLATE']:
#             geo_act['EMBEDDED'] = False
            
#         mat_a = weld_type and 'A' in weld_type.upper()
#         mat_b = weld_type and 'B' in weld_type.upper()
        
#         life_color = GREEN if life and life > 20 else AMBER if life and life > 5 else RED if life else GRAY
#         life_str = f'{life:.1f}' if life else '--'
#         fm_str = fm.replace('_', ' ') if fm else 'Pending'
        
#         return f'''
#         <svg viewBox="0 0 1800 1400" xmlns="http://www.w3.org/2000/svg" 
#              style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
#             <defs>
#                 <marker id="arr" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="#94a3b8"/>
#                 </marker>
#                 <marker id="arrG" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="{GREEN}"/>
#                 </marker>
#                 <marker id="arrR" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
#                     <polygon points="0 0, 10 3.5, 0 7" fill="{RED}"/>
#                 </marker>
#                 <filter id="sh"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.1"/></filter>
#             </defs>
            
#             <!-- ========================================================================== -->
#             <!-- INPUTS SECTION -->
#             <!-- ========================================================================== -->
#             <text x="50" y="40" class="zoom-1" fill="#64748b" font-size="14" font-weight="700" letter-spacing="0.15em">INPUTS</text>
            
#             <!-- GEOMETRY CARD -->
#             <g class="zoom-1" transform="translate(50, 60)">
#                 <rect width="220" height="280" rx="12" fill="white" stroke="#e2e8f0" stroke-width="1.5" filter="url(#sh)"/>
#                 <rect width="220" height="40" rx="12" fill="{BLUE}10"/>
#                 <text x="16" y="27" fill="{BLUE}" font-size="13" font-weight="600">📐 Geometry</text>
                
#                 {self._option(12, 50, 196, 'EXTERNAL', 'M.7.3.4 + P.10.4', geo_act.get('EXTERNAL'), BLUE)}
#                 {self._option(12, 92, 196, 'INTERNAL', 'M.7.3.2 + P.10.2', geo_act.get('INTERNAL'), BLUE)}
#                 {self._option(12, 134, 196, 'EMBEDDED', 'M.7.3.6 + P.10.6', geo_act.get('EMBEDDED'), BLUE)}
#                 {self._option(12, 176, 196, 'PLATE', 'M.4.1 + P.6.1', geo_act.get('PLATE'), BLUE)}
#                 {self._option(12, 218, 196, 'EMB_PLATE', 'M.4.3 + P.6.3', geo_act.get('EMB_PLATE'), BLUE)}
#             </g>
            
#             <!-- MATERIAL CARD -->
#             <g class="zoom-1" transform="translate(290, 60)">
#                 <rect width="200" height="150" rx="12" fill="white" stroke="#e2e8f0" stroke-width="1.5" filter="url(#sh)"/>
#                 <rect width="200" height="40" rx="12" fill="{PURPLE}10"/>
#                 <text x="16" y="27" fill="{PURPLE}" font-size="13" font-weight="600">🔧 Material</text>
                
#                 {self._option(12, 50, 176, 'Type A', 'σy=529, σu=691 MPa', mat_a, PURPLE)}
#                 {self._option(12, 92, 176, 'Type B', 'σy=555, σu=625 MPa', mat_b, PURPLE)}
#             </g>
            
#             <!-- ENVIRONMENT CARD -->
#             <g class="zoom-1" transform="translate(510, 60)">
#                 <rect width="240" height="280" rx="12" fill="white" stroke="#e2e8f0" stroke-width="1.5" filter="url(#sh)"/>
#                 <rect width="240" height="40" rx="12" fill="{CYAN}10"/>
#                 <text x="16" y="27" fill="{CYAN}" font-size="13" font-weight="600">💧 Environment</text>
                
#                 {self._option(12, 50, 216, 'AIR', 'Standard constants', env == 'AIR', CYAN)}
#                 {self._option(12, 92, 216, 'MARINE', 'Corrosion fatigue', env == 'MARINE', CYAN)}
                
#                 <text x="12" y="150" fill="#94a3b8" font-size="10">Cathodic Protection:</text>
#                 {self._pill(12, 158, 65, 'FREE', cp and 'FREE' in str(cp).upper(), CYAN)}
#                 {self._pill(82, 158, 65, '-850mV', cp and '850' in str(cp), CYAN)}
#                 {self._pill(152, 158, 70, '-1100mV', cp and '1100' in str(cp), CYAN)}
                
#                 <text x="12" y="205" fill="#94a3b8" font-size="10">Crack Location:</text>
#                 {self._pill(12, 213, 70, 'In-weld', in_weld, PURPLE)}
#                 {self._pill(88, 213, 60, 'Parent', not in_weld, PURPLE)}
#             </g>
            
#             <!-- LOADING CARD -->
#             <g class="zoom-1" transform="translate(770, 60)">
#                 <rect width="180" height="150" rx="12" fill="white" stroke="#e2e8f0" stroke-width="1.5" filter="url(#sh)"/>
#                 <rect width="180" height="40" rx="12" fill="{AMBER}10"/>
#                 <text x="16" y="27" fill="{AMBER}" font-size="13" font-weight="600">📊 Loading</text>
                
#                 <text x="90" y="80" fill="{AMBER}" font-size="28" font-weight="700" text-anchor="middle">{cycles}</text>
#                 <text x="90" y="100" fill="#94a3b8" font-size="11" text-anchor="middle">cycles/year</text>
#                 <text x="90" y="130" fill="#64748b" font-size="13" text-anchor="middle">{bins} stress bins</text>
#             </g>
            
#             <!-- Arrow to Derived -->
#             <g class="zoom-1">
#                 <line x1="500" y1="350" x2="500" y2="400" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#                 <text x="510" y="380" fill="#94a3b8" font-size="10">Determines constants</text>
#             </g>
            
#             <!-- ========================================================================== -->
#             <!-- DERIVED CONSTANTS -->
#             <!-- ========================================================================== -->
            
#             <!-- ZOOM LEVEL 1: Simple bar -->
#             <g class="zoom-1 zoom-1-only" transform="translate(50, 410)">
#                 <rect width="900" height="60" rx="10" fill="white" stroke="#e2e8f0" filter="url(#sh)"/>
#                 <text x="20" y="25" fill="#64748b" font-size="11" font-weight="600">DERIVED CONSTANTS</text>
#                 <text x="20" y="45" fill="#94a3b8" font-size="10">Geometry -> Equations | Material -> Lr_max | Environment -> Paris C,m | Fixed -> km, Pm0</text>
#             </g>
            
#             <!-- ZOOM LEVEL 2+: Expanded cards -->
#             <g class="zoom-2" transform="translate(50, 410)">
#                 <text x="0" y="-10" fill="#64748b" font-size="12" font-weight="700" letter-spacing="0.1em">DERIVED CONSTANTS</text>
                
#                 <!-- From Geometry -->
#                 <g transform="translate(0, 10)">
#                     <rect width="210" height="90" rx="8" fill="white" stroke="{BLUE}" stroke-width="1.5"/>
#                     <text x="12" y="24" fill="{BLUE}" font-size="11" font-weight="600">From Geometry</text>
#                     <text x="12" y="45" fill="#334155" font-size="10">BS7910 Annex M equations</text>
#                     <text x="12" y="60" fill="#334155" font-size="10">BS7910 Annex P equations</text>
#                     <text x="12" y="80" fill="#94a3b8" font-size="9">Mm, Mk, fw, M factors</text>
#                 </g>
                
#                 <!-- From Material -->
#                 <g transform="translate(230, 10)">
#                     <rect width="210" height="90" rx="8" fill="white" stroke="{PURPLE}" stroke-width="1.5"/>
#                     <text x="12" y="24" fill="{PURPLE}" font-size="11" font-weight="600">From Material</text>
#                     <text x="12" y="45" fill="#334155" font-size="10">σy, σu properties</text>
#                     <text x="12" y="60" fill="#334155" font-size="10">Lr_max = (σy+σu)/(2σy)</text>
#                     <text x="12" y="80" fill="#94a3b8" font-size="9">Kmat fracture toughness</text>
#                 </g>
                
#                 <!-- From Environment -->
#                 <g transform="translate(460, 10)">
#                     <rect width="220" height="90" rx="8" fill="white" stroke="{CYAN}" stroke-width="1.5"/>
#                     <text x="12" y="24" fill="{CYAN}" font-size="11" font-weight="600">From Environment</text>
#                     <text x="12" y="45" fill="#334155" font-size="10">Paris: C₁, m₁ (Stage 1)</text>
#                     <text x="12" y="60" fill="#334155" font-size="10">Paris: C₂, m₂ (Stage 2)</text>
#                     <text x="12" y="80" fill="#94a3b8" font-size="9">ΔKth, ΔKtr thresholds</text>
#                 </g>
                
#                 <!-- Fixed -->
#                 <g transform="translate(700, 10)">
#                     <rect width="180" height="90" rx="8" fill="white" stroke="#94a3b8" stroke-width="1.5"/>
#                     <text x="12" y="24" fill="#64748b" font-size="11" font-weight="600">Fixed Constants</text>
#                     <text x="12" y="45" fill="#334155" font-size="10">km = 1.1 (misalignment)</text>
#                     <text x="12" y="60" fill="#334155" font-size="10">Pm0 = 0.8×σy</text>
#                     <text x="12" y="80" fill="#94a3b8" font-size="9">Static reference stress</text>
#                 </g>
#             </g>
            
#             <!-- Arrow to Loop -->
#             <g class="zoom-1">
#                 <line x1="500" y1="520" x2="500" y2="570" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#             </g>
            
#             <!-- ========================================================================== -->
#             <!-- MAIN LOOP -->
#             <!-- ========================================================================== -->
#             <g transform="translate(50, 580)">
#                 <!-- Loop container -->
#                 <rect class="zoom-1" width="1400" height="480" rx="12" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
#                 <rect class="zoom-1" width="1400" height="50" rx="12" fill="{PURPLE}"/>
#                 <text class="zoom-1" x="25" y="32" fill="white" font-size="15" font-weight="700">🔄 MAIN LOOP</text>
#                 <text class="zoom-1" x="160" y="32" fill="#c4b5fd" font-size="12">for year = 0 -> 60:  for each (Δσ, N) in histogram:</text>
                
#                 <!-- START -->
#                 <g class="zoom-1" transform="translate(50, 130)">
#                     <circle r="40" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
#                     <text y="-5" fill="#64748b" font-size="12" text-anchor="middle" font-weight="600">START</text>
#                     <text y="12" fill="#94a3b8" font-size="10" text-anchor="middle">a, c</text>
#                 </g>
                
#                 <line class="zoom-1" x1="90" y1="130" x2="140" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
                
#                 <!-- ==================================================================== -->
#                 <!-- STEP 1: K CALCULATION -->
#                 <!-- ==================================================================== -->
                
#                 <!-- ZOOM 1: Simple block -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(150, 80)">
#                     <rect width="180" height="100" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#                     <rect width="180" height="35" rx="10" fill="{PURPLE}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">K Calculation</text>
#                     <text x="15" y="60" fill="#334155" font-size="10">K = M·fw·kt·Mk·Mm·σ·√πa</text>
#                     <text x="15" y="80" fill="{BLUE}" font-size="9">Zoom in for factors -></text>
#                 </g>
                
#                 <!-- ZOOM 2+: Expanded K calculation -->
#                 <g class="zoom-2" transform="translate(150, 65)">
#                     <rect width="320" height="180" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#                     <rect width="320" height="35" rx="10" fill="{PURPLE}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">Stress Intensity Factor K</text>
                    
#                     <text x="15" y="55" fill="#334155" font-size="11" font-weight="500">K = M · fw · kt · Mk · km · Mm · Pm · √(πa)</text>
                    
#                     <!-- Factor boxes -->
#                     <g transform="translate(15, 70)">
#                         <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
#                         <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mm</text>
#                         <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">geometry</text>
#                     </g>
#                     <g transform="translate(65, 70)">
#                         <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
#                         <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mk</text>
#                         <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">weld toe</text>
#                     </g>
#                     <g transform="translate(115, 70)">
#                         <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
#                         <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">fw</text>
#                         <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">width</text>
#                     </g>
#                     <g transform="translate(165, 70)">
#                         <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
#                         <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">M</text>
#                         <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">bulging</text>
#                     </g>
#                     <g transform="translate(215, 70)">
#                         <rect width="45" height="35" rx="4" fill="{AMBER}15" stroke="{AMBER}"/>
#                         <text x="22" y="15" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">kt</text>
#                         <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">SCF</text>
#                     </g>
#                     <g transform="translate(265, 70)">
#                         <rect width="45" height="35" rx="4" fill="#64748b15" stroke="#94a3b8"/>
#                         <text x="22" y="15" fill="#64748b" font-size="10" text-anchor="middle" font-weight="600">km</text>
#                         <text x="22" y="28" fill="#94a3b8" font-size="7" text-anchor="middle">=1.1</text>
#                     </g>
                    
#                     <text x="15" y="130" fill="#94a3b8" font-size="9">Annex M: geometry factors | Annex P: parametric solutions</text>
                    
#                     <!-- Outputs -->
#                     <rect x="15" y="145" width="140" height="25" rx="4" fill="{GREEN}10" stroke="{GREEN}"/>
#                     <text x="85" y="162" fill="{GREEN}" font-size="9" text-anchor="middle">-> K to FAD (static)</text>
#                     <rect x="165" y="145" width="140" height="25" rx="4" fill="{AMBER}10" stroke="{AMBER}"/>
#                     <text x="235" y="162" fill="{AMBER}" font-size="9" text-anchor="middle">-> ΔK to Growth</text>
#                 </g>
                
#                 <!-- Arrow K -> FAD -->
#                 <g class="zoom-1 zoom-1-only">
#                     <line x1="330" y1="130" x2="400" y2="130" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
#                     <text x="365" y="120" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
#                 </g>
#                 <g class="zoom-2">
#                     <line x1="470" y1="155" x2="530" y2="155" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
#                     <text x="500" y="145" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
#                 </g>
                
#                 <!-- ==================================================================== -->
#                 <!-- STEP 2: FAD CHECK -->
#                 <!-- ==================================================================== -->
                
#                 <!-- ZOOM 1: Simple block -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(410, 80)">
#                     <rect width="180" height="100" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
#                     <rect width="180" height="35" rx="10" fill="{GREEN}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">FAD Check</text>
#                     <text x="15" y="55" fill="#334155" font-size="10">Kr = K/Kmat</text>
#                     <text x="15" y="70" fill="#334155" font-size="10">Lr = σref/σy</text>
#                     <text x="15" y="88" fill="{AMBER}" font-size="8">! Static loads</text>
#                 </g>
                
#                 <!-- ZOOM 2+: Expanded FAD -->
#                 <g class="zoom-2" transform="translate(540, 65)">
#                     <rect width="380" height="220" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
#                     <rect width="380" height="35" rx="10" fill="{GREEN}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">Failure Assessment Diagram</text>
                    
#                     <!-- Warning -->
#                     <rect x="15" y="45" width="350" height="25" rx="4" fill="#fef3c7" stroke="{AMBER}"/>
#                     <text x="25" y="62" fill="#92400e" font-size="9">! Uses STATIC loads: Pm0 = 0.8×σy (not fatigue Pm)</text>
                    
#                     <!-- Kr box -->
#                     <g transform="translate(15, 80)">
#                         <rect width="100" height="55" rx="6" fill="{PURPLE}10" stroke="{PURPLE}"/>
#                         <text x="50" y="20" fill="{PURPLE}" font-size="11" text-anchor="middle" font-weight="600">Kr</text>
#                         <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= K / Kmat</text>
#                         <text x="50" y="48" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">{f'{final_kr:.3f}' if final_kr else '--'}</text>
#                     </g>
                    
#                     <!-- Lr box -->
#                     <g transform="translate(125, 80)">
#                         <rect width="100" height="55" rx="6" fill="{GREEN}10" stroke="{GREEN}"/>
#                         <text x="50" y="20" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">Lr</text>
#                         <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= σref / σy</text>
#                         <text x="50" y="48" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="600">{f'{final_lr:.3f}' if final_lr else '--'}</text>
#                     </g>
                    
#                     <!-- Mini FAD curve -->
#                     <g transform="translate(235, 80)">
#                         <rect width="130" height="90" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
#                         <path d="M15 80 Q40 20 70 35 Q100 55 115 80" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
#                         <line x1="15" y1="80" x2="120" y2="80" stroke="#cbd5e1"/>
#                         <line x1="15" y1="80" x2="15" y2="15" stroke="#cbd5e1"/>
#                         <text x="70" y="75" fill="{GREEN}" font-size="8" text-anchor="middle">SAFE</text>
#                         {f'<circle cx="{15 + min((final_lr or 0)/1.2, 1)*105}" cy="{80 - min((final_kr or 0), 1)*60}" r="4" fill="{life_color}"/>' if final_kr else ''}
#                     </g>
                    
#                     <!-- Decision -->
#                     <rect x="15" y="145" width="350" height="30" rx="4" fill="#f8fafc"/>
#                     <text x="30" y="165" fill="#334155" font-size="10">Check: Kr ≤ f(Lr)?  where f(Lr) = (1+0.5Lr²)^(-0.5) × [0.3+0.7exp(-μLr⁶)]</text>
                    
#                     <g transform="translate(15, 185)">
#                         <rect width="80" height="25" rx="4" fill="{GREEN}20" stroke="{GREEN}"/>
#                         <text x="40" y="17" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">OK SAFE</text>
#                     </g>
#                     <text x="105" y="202" fill="#64748b" font-size="10">-> Continue</text>
                    
#                     <g transform="translate(200, 185)">
#                         <rect width="80" height="25" rx="4" fill="{RED}20" stroke="{RED}"/>
#                         <text x="40" y="17" fill="{RED}" font-size="9" text-anchor="middle" font-weight="600">X FAIL</text>
#                     </g>
#                     <text x="290" y="202" fill="#64748b" font-size="10">-> EXIT</text>
#                 </g>
                
#                 <!-- Arrow FAD -> Decision -->
#                 <g class="zoom-1 zoom-1-only">
#                     <line x1="590" y1="130" x2="660" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#                 </g>
                
#                 <!-- Decision diamond -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(720, 130)">
#                     <polygon points="0,-40 55,0 0,40 -55,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#                     <text y="-8" fill="#92400e" font-size="11" text-anchor="middle" font-weight="700">Safe?</text>
#                     <text y="8" fill="#92400e" font-size="9" text-anchor="middle">Kr ≤ f(Lr)</text>
#                 </g>
                
#                 <!-- YES/NO paths (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only">
#                     <line x1="720" y1="170" x2="720" y2="250" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#                     <text x="735" y="210" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
                    
#                     <line x1="775" y1="130" x2="870" y2="130" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
#                     <text x="820" y="120" fill="{RED}" font-size="11" font-weight="700">NO</text>
                    
#                     <rect x="880" y="105" width="80" height="50" rx="8" fill="{RED}"/>
#                     <text x="920" y="135" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
#                 </g>
                
#                 <!-- Decision for zoom 2 -->
#                 <g class="zoom-2" transform="translate(950, 155)">
#                     <polygon points="0,-45 60,0 0,45 -60,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#                     <text y="-10" fill="#92400e" font-size="12" text-anchor="middle" font-weight="700">Safe?</text>
#                     <text y="8" fill="#92400e" font-size="10" text-anchor="middle">Kr ≤ f(Lr)</text>
                    
#                     <!-- YES -->
#                     <line x1="0" y1="45" x2="0" y2="100" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#                     <text x="15" y="75" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
                    
#                     <!-- NO -->
#                     <line x1="60" y1="0" x2="140" y2="0" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
#                     <text x="100" y="-10" fill="{RED}" font-size="11" font-weight="700">NO</text>
                    
#                     <rect x="150" y="-25" width="80" height="50" rx="8" fill="{RED}"/>
#                     <text x="190" y="5" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
#                 </g>
                
#                 <!-- ==================================================================== -->
#                 <!-- STEP 3: CRACK GROWTH -->
#                 <!-- ==================================================================== -->
                
#                 <!-- ZOOM 1: Simple block -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(620, 260)">
#                     <rect width="200" height="100" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
#                     <rect width="200" height="35" rx="10" fill="{AMBER}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth</text>
#                     <text x="15" y="55" fill="#334155" font-size="10">da/dN = C · ΔK^m</text>
#                     <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage Paris Law</text>
#                     <text x="15" y="88" fill="{CYAN}" font-size="8">Zoom in for stages -></text>
#                 </g>
                
#                 <!-- ZOOM 2+: Expanded Growth -->
#                 <g class="zoom-2" transform="translate(830, 270)">
#                     <rect width="380" height="180" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
#                     <rect width="380" height="35" rx="10" fill="{AMBER}"/>
#                     <circle cx="22" cy="17" r="12" fill="white"/>
#                     <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
#                     <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth (Paris Law)</text>
                    
#                     <text x="15" y="55" fill="#334155" font-size="12" font-weight="500">da/dN = C · ΔK^m</text>
#                     <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage law from BS7910 Table 8.1</text>
                    
#                     <!-- Stage boxes -->
#                     <g transform="translate(15, 85)">
#                         <rect width="170" height="50" rx="6" fill="{AMBER}15" stroke="{AMBER}"/>
#                         <text x="85" y="18" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">Stage 1: ΔK &lt; ΔKtr</text>
#                         <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">Higher m ≈ 5.1</text>
#                         <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Steeper slope</text>
#                     </g>
#                     <g transform="translate(195, 85)">
#                         <rect width="170" height="50" rx="6" fill="#ea580c20" stroke="#ea580c"/>
#                         <text x="85" y="18" fill="#ea580c" font-size="10" text-anchor="middle" font-weight="600">Stage 2: ΔK ≥ ΔKtr</text>
#                         <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">Lower m ≈ 2.9</text>
#                         <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Shallower slope</text>
#                     </g>
                    
#                     <!-- Output -->
#                     <rect x="15" y="145" width="350" height="25" rx="4" fill="#f8fafc"/>
#                     <text x="25" y="162" fill="#334155" font-size="9">Δa = (da/dN) × N_cycles -> a_new = a + Δa | ! K in MPa√mm</text>
#                 </g>
                
#                 <!-- Arrow Growth -> Update (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only">
#                     <line x1="620" y1="310" x2="550" y2="310" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
#                     <text x="580" y="300" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
#                 </g>
                
#                 <!-- Arrow Growth -> Update (zoom 2) -->
#                 <g class="zoom-2">
#                     <line x1="830" y1="360" x2="750" y2="360" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
#                     <text x="790" y="350" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
#                 </g>
                
#                 <!-- UPDATE box (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(420, 280)">
#                     <rect width="120" height="60" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#                     <text x="60" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update</text>
#                     <text x="60" y="40" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">a += Δa</text>
#                     <text x="60" y="54" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">c += Δc</text>
#                 </g>
                
#                 <!-- UPDATE box (zoom 2) -->
#                 <g class="zoom-2" transform="translate(600, 330)">
#                     <rect width="140" height="70" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#                     <text x="70" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update Crack</text>
#                     <text x="70" y="42" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">a_new = a + Δa</text>
#                     <text x="70" y="58" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">c_new = c + Δc</text>
#                 </g>
                
#                 <!-- Arrow Update -> Check (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only">
#                     <line x1="420" y1="310" x2="350" y2="310" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#                 </g>
                
#                 <!-- Arrow Update -> Check (zoom 2) -->
#                 <g class="zoom-2">
#                     <line x1="600" y1="365" x2="520" y2="365" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#                 </g>
                
#                 <!-- CHECK box (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only" transform="translate(200, 275)">
#                     <rect width="140" height="70" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
#                     <text x="70" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Limits</text>
#                     <text x="70" y="42" fill="#64748b" font-size="9" text-anchor="middle">a ≥ B? (through wall)</text>
#                     <text x="70" y="58" fill="#64748b" font-size="9" text-anchor="middle">a/c > 1? year > 60?</text>
#                 </g>
                
#                 <!-- CHECK box (zoom 2) -->
#                 <g class="zoom-2" transform="translate(320, 320)">
#                     <rect width="190" height="100" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
#                     <text x="95" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Termination</text>
#                     <text x="20" y="45" fill="#64748b" font-size="10">• a ≥ B (through wall)</text>
#                     <text x="20" y="62" fill="#64748b" font-size="10">• a/c > 1.0 (invalid geometry)</text>
#                     <text x="20" y="79" fill="#64748b" font-size="10">• year > 60</text>
#                     <text x="20" y="96" fill="{RED}" font-size="9">Any true -> EXIT</text>
#                 </g>
                
#                 <!-- Loop back arrow (zoom 1) -->
#                 <g class="zoom-1 zoom-1-only">
#                     <path d="M 200 310 L 80 310 L 80 170" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#                     <text x="100" y="300" fill="{GREEN}" font-size="10" font-weight="600">Continue</text>
#                 </g>
                
#                 <!-- Loop back arrow (zoom 2) -->
#                 <g class="zoom-2">
#                     <path d="M 320 370 L 100 370 L 100 200" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#                     <text x="140" y="360" fill="{GREEN}" font-size="10" font-weight="600">Continue to next bin/year</text>
#                 </g>
#             </g>
            
#             <!-- Arrow Loop -> Results -->
#             <g class="zoom-1">
#                 <line x1="500" y1="1070" x2="500" y2="1120" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#                 <text x="510" y="1100" fill="#94a3b8" font-size="10">On termination</text>
#             </g>
            
#             <!-- ========================================================================== -->
#             <!-- RESULTS -->
#             <!-- ========================================================================== -->
#             <text class="zoom-1" x="50" y="1150" fill="#64748b" font-size="14" font-weight="700" letter-spacing="0.15em">RESULTS</text>
            
#             <!-- Life -->
#             <g class="zoom-1" transform="translate(50, 1170)">
#                 <rect width="180" height="140" rx="12" fill="white" stroke="{life_color}" stroke-width="3" filter="url(#sh)"/>
#                 <text x="90" y="35" fill="#94a3b8" font-size="11" text-anchor="middle">Remaining Life</text>
#                 <text x="90" y="90" fill="{life_color}" font-size="48" text-anchor="middle" font-weight="700">{life_str}</text>
#                 <text x="90" y="120" fill="#94a3b8" font-size="14" text-anchor="middle">years</text>
#             </g>
            
#             <!-- Termination Mode -->
#             <g class="zoom-1" transform="translate(260, 1170)">
#                 <rect width="220" height="140" rx="12" fill="white" stroke="{RED if fm == 'FAD_EXCEEDED' else AMBER if fm == 'CRACK_THROUGH' else GREEN if fm in ('STABLE', 'MAX_YEARS') else GRAY}" stroke-width="3" filter="url(#sh)"/>
#                 <text x="110" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Termination Mode</text>
#                 <text x="110" y="60" fill="{RED if fm == 'FAD_EXCEEDED' else AMBER if fm == 'CRACK_THROUGH' else GREEN if fm in ('STABLE', 'MAX_YEARS') else GRAY}" font-size="16" text-anchor="middle" font-weight="700">{fm_str}</text>
                
#                 <text x="25" y="90" fill="{RED if fm == 'FAD_EXCEEDED' else '#cbd5e1'}" font-size="10">{'●' if fm == 'FAD_EXCEEDED' else '○'} FAD_EXCEEDED</text>
#                 <text x="25" y="107" fill="{AMBER if fm == 'CRACK_THROUGH' else '#cbd5e1'}" font-size="10">{'●' if fm == 'CRACK_THROUGH' else '○'} CRACK_THROUGH</text>
#                 <text x="25" y="124" fill="{GREEN if fm in ('STABLE', 'MAX_YEARS') else '#cbd5e1'}" font-size="10">{'●' if fm in ('STABLE', 'MAX_YEARS') else '○'} STABLE / MAX_YEARS</text>
#             </g>
            
#             <!-- Final State -->
#             <g class="zoom-1" transform="translate(510, 1170)">
#                 <rect width="200" height="140" rx="12" fill="white" stroke="#e2e8f0" filter="url(#sh)"/>
#                 <text x="100" y="30" fill="#94a3b8" font-size="11" text-anchor="middle">Final Crack State</text>
                
#                 <text x="25" y="60" fill="#94a3b8" font-size="10">a</text>
#                 <text x="175" y="60" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{f'{getattr(getattr(self._state, "analysis", None), "final_a_mm", None):.2f} mm' if getattr(getattr(self._state, "analysis", None), "final_a_mm", None) else '--'}</text>
                
#                 <text x="25" y="82" fill="#94a3b8" font-size="10">2c</text>
#                 <text x="175" y="82" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{f'{getattr(getattr(self._state, "analysis", None), "final_2c_mm", None):.2f} mm' if getattr(getattr(self._state, "analysis", None), "final_2c_mm", None) else '--'}</text>
                
#                 <text x="25" y="104" fill="#94a3b8" font-size="10">Kr</text>
#                 <text x="175" y="104" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{f'{final_kr:.4f}' if final_kr else '--'}</text>
                
#                 <text x="25" y="126" fill="#94a3b8" font-size="10">Lr</text>
#                 <text x="175" y="126" fill="#334155" font-size="12" text-anchor="end" font-family="monospace">{f'{final_lr:.4f}' if final_lr else '--'}</text>
#             </g>
#         </svg>
#         '''
    
#     def _option(self, x, y, w, label, sub, is_active, color):
#         """Option row SVG."""
#         fill = f'{color}15' if is_active else '#f8fafc'
#         stroke = color if is_active else '#e2e8f0'
#         txt = color if is_active else '#64748b'
#         sw = '2' if is_active else '1'
#         check = f'<text x="{w-14}" y="18" fill="{color}" font-size="12" font-weight="600">OK</text>' if is_active else ''
#         return f'''
#         <g transform="translate({x},{y})">
#             <rect width="{w}" height="38" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
#             <text x="10" y="16" fill="{txt}" font-size="11" font-weight="{'600' if is_active else '400'}">{label}</text>
#             <text x="10" y="30" fill="#94a3b8" font-size="9">{sub}</text>
#             {check}
#         </g>'''
    
#     def _pill(self, x, y, w, label, is_active, color):
#         """Small pill SVG."""
#         fill = color if is_active else '#f1f5f9'
#         txt = 'white' if is_active else '#94a3b8'
#         return f'''
#         <g transform="translate({x},{y})">
#             <rect width="{w}" height="24" rx="4" fill="{fill}"/>
#             <text x="{w/2}" y="16" fill="{txt}" font-size="9" text-anchor="middle" font-weight="{'600' if is_active else '400'}">{label}</text>
#         </g>'''
    
#     def _get_enum(self, obj, attr: str) -> str:
#         """Get enum value as string."""
#         if obj is None:
#             return None
#         val = getattr(obj, attr, None)
#         if val is None:
#             return None
#         return val.value if hasattr(val, 'value') else str(val)
    
#     def update(self):
#         """Update the flowchart."""
#         pass