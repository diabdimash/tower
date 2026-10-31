# """
# Semantic Zoom Calculation Pipeline Flowchart.

# Main orchestrator that combines all sections into a complete flowchart.
# Blocks split into more detailed sub-blocks as you zoom in:
# - 60-100%: Overview blocks with key equations
# - 120-150%: Medium detail with factor breakdowns
# - 180%+: Full detail with all sub-steps and warnings

# Usage:
#     from .flowchart import CalculationPipelineFlowchart
    
#     flowchart = CalculationPipelineFlowchart(state)
# """

# from typing import Optional, TYPE_CHECKING, Dict, Any
# from nicegui import ui

# from .styles import (
#     get_head_html, get_panzoom_init_js,
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY
# )
# from .svg_utils import get_svg_defs
# from .input_cards import inputs_section
# from .main_loop import main_loop_section
# from .results import results_section

# if TYPE_CHECKING:
#     from app.screens.fatigue.single.state import FatigueSingleState


# # Weld type to material properties mapping
# WELD_INFO = {
#     'B': {
#         'name': 'Pipe-Pipe (B)',
#         'mat_set': 'PP',
#         'default_sigma_y': 555,
#         'default_sigma_u': 625,
#         'ref_pm_ratio': 0.80,
#     },
#     'A': {
#         'name': 'Box End (A)',
#         'mat_set': 'PF',
#         'default_sigma_y': 529,
#         'default_sigma_u': 691,
#         'ref_pm_ratio': 0.67,
#     },
#     'C': {
#         'name': 'Pin End (C)',
#         'mat_set': 'PF',
#         'default_sigma_y': 529,
#         'default_sigma_u': 691,
#         'ref_pm_ratio': 0.67,
#     },
# }


# class CalculationPipelineFlowchart:
#     """
#     Semantic zoom flowchart - blocks split into details on zoom.
    
#     The flowchart shows the complete calculation pipeline:
#     1. INPUTS - Geometry, Material, Environment, Loading, Initial Crack
#     2. DERIVED CONSTANTS - Values computed from inputs
#     3. MAIN LOOP - K calculation, FAD check, Crack growth
#     4. RESULTS - Life, termination mode, final state
#     """
    
#     def __init__(self, state: 'FatigueSingleState'):
#         self._state = state
#         self._svg_el = None
#         self._build_ui()
    
#     def _build_ui(self):
#         """Build the semantic zoom SVG with controls."""
#         # Add CSS and panzoom script to head
#         ui.add_head_html(get_head_html())
        
#         # Extract data from state
#         data = self._extract_data()
        
#         # Generate complete SVG
#         svg = self._generate_svg(data)
        
#         # Build UI container
#         with ui.element('div').classes('w-full h-full sz-wrap'):
#             self._svg_el = ui.html(svg).classes('sz-svg')
            
#             # Zoom controls
#             with ui.element('div').classes('sz-ctrl'):
#                 ui.element('button').classes('sz-btn').props('id="sz-out"').text = '−'
#                 ui.element('span').classes('sz-level').props('id="sz-level"').text = '60%'
#                 ui.element('button').classes('sz-btn').props('id="sz-in"').text = '+'
#                 ui.element('button').classes('sz-btn').props('id="sz-reset"').text = '↺'
#                 ui.element('span').classes('sz-hint').props('id="sz-hint"').text = 'Zoom in for details'
            
#             # Initialize panzoom
#             ui.run_javascript(get_panzoom_init_js(initial_zoom=0.6))
    
#     def _extract_data(self) -> Dict[str, Any]:
#         """Extract all relevant data from state."""
#         session = getattr(self._state, 'session', None)
#         result = getattr(self._state, 'analysis', None)
#         histogram = getattr(self._state, 'histogram', None)
        
#         # Geometry
#         od_mm = getattr(session, 'outer_diameter_mm', 323.85) if session else 323.85
#         wt_mm = getattr(session, 'wall_thickness_mm', 31.75) if session else 31.75
        
#         # Crack location
#         crack_loc = getattr(session, 'crack_location', 'EXT') if session else 'EXT'
        
#         # Weld type and material
#         weld_type = getattr(session, 'weld_type', 'B') if session else 'B'
#         weld = WELD_INFO.get(weld_type, WELD_INFO['B'])
        
#         # Get actual material values if available
#         sigma_y = weld['default_sigma_y']
#         sigma_u = weld['default_sigma_u']
#         kmat = 225.0
#         ref_pm = weld['ref_pm_ratio']
        
#         if session and hasattr(session, 'get_material'):
#             try:
#                 mat = session.get_material()
#                 sigma_y = mat.yield_strength_mpa
#                 sigma_u = mat.ultimate_strength_mpa
#                 kmat = mat.kmat_mpa_sqrt_m
#             except:
#                 pass
        
#         if session and hasattr(session, 'get_ref_membrane_ratio'):
#             try:
#                 ref_pm = session.get_ref_membrane_ratio()
#             except:
#                 pass
        
#         # Environment
#         env = getattr(session, 'environment', 'MARINE') if session else 'MARINE'
#         cp = getattr(session, 'cathodic_protection', '-850') if session else '-850'
#         in_weld = getattr(session, 'in_weld', True) if session else True
#         paris = self._get_paris_params(env, cp, in_weld)
        
#         # Initial crack
#         init_a = getattr(session, 'initial_a_mm', 0.5) if session else 0.5
#         init_2c = getattr(session, 'initial_2c_mm', 2.0) if session else 2.0
        
#         # Histogram
#         cycles = '--'
#         bins = '--'
#         if histogram:
#             if hasattr(histogram, 'total_cycles'):
#                 cycles = f'{histogram.total_cycles:,.0f}'
#             if hasattr(histogram, 'num_bins'):
#                 bins = str(histogram.num_bins)
        
#         depth_ft = getattr(session, 'water_depth_ft', 5000) if session else 5000
        
#         # Results
#         life = getattr(result, 'remaining_life_years', None) if result else None
#         fm = self._get_enum(result, 'failure_mode') if result else None
#         final_a = getattr(result, 'final_a_mm', None) if result else None
#         final_2c = getattr(result, 'final_2c_mm', None) if result else None
#         final_kr = getattr(result, 'final_Kr', None) if result else None
#         final_lr = getattr(result, 'final_Lr', None) if result else None
        
#         # Life color for visual indicators
#         if life is None:
#             life_color = GRAY
#         elif life > 20:
#             life_color = GREEN
#         elif life > 5:
#             life_color = AMBER
#         else:
#             life_color = RED
        
#         return {
#             'od_mm': od_mm,
#             'wt_mm': wt_mm,
#             'crack_loc': crack_loc,
#             'weld_type': weld_type,
#             'sigma_y': sigma_y,
#             'sigma_u': sigma_u,
#             'kmat': kmat,
#             'ref_pm': ref_pm,
#             'env': env,
#             'cp': cp,
#             'in_weld': in_weld,
#             'paris': paris,
#             'init_a': init_a,
#             'init_2c': init_2c,
#             'cycles': cycles,
#             'bins': bins,
#             'depth_ft': depth_ft,
#             'life': life,
#             'fm': fm,
#             'final_a': final_a,
#             'final_2c': final_2c,
#             'final_kr': final_kr,
#             'final_lr': final_lr,
#             'life_color': life_color,
#         }
    
#     def _get_paris_params(self, env: str, cp: str, in_weld: bool) -> Dict[str, Any]:
#         """Get Paris law parameters based on environment settings."""
#         if env == 'AIR':
#             return {
#                 'm1': 5.10, 'm2': 2.88, 
#                 'dk_th': 63, 'dk_tr': 196, 
#                 'severity': 'low', 
#                 'desc': 'Standard air'
#             }
        
#         # Marine environment
#         if 'FREE' in str(cp).upper():
#             return {
#                 'm1': 3.42, 'm2': 3.42, 
#                 'dk_th': 0, 'dk_tr': 0, 
#                 'severity': 'high', 
#                 'desc': 'Free corrosion'
#             }
#         elif '1100' in str(cp):
#             return {
#                 'm1': 3.32, 'm2': 3.32, 
#                 'dk_th': 0, 'dk_tr': 0, 
#                 'severity': 'medium', 
#                 'desc': '-1100mV CP'
#             }
#         else:  # -850mV
#             if in_weld:
#                 return {
#                     'm1': 4.30, 'm2': 3.00, 
#                     'dk_th': 57, 'dk_tr': 405, 
#                     'severity': 'medium', 
#                     'desc': '-850mV in-weld'
#                 }
#             else:
#                 return {
#                     'm1': 3.50, 'm2': 3.00, 
#                     'dk_th': 170, 'dk_tr': 405, 
#                     'severity': 'low', 
#                     'desc': '-850mV parent'
#                 }
    
#     def _get_enum(self, obj, attr: str) -> Optional[str]:
#         """Get enum value as string."""
#         if obj is None:
#             return None
#         val = getattr(obj, attr, None)
#         if val is None:
#             return None
#         return val.value if hasattr(val, 'value') else str(val)
    
#     def _generate_svg(self, data: Dict[str, Any]) -> str:
#         """Generate complete SVG with all sections."""
#         return f'''
#         <svg viewBox="0 0 1800 1500" xmlns="http://www.w3.org/2000/svg" 
#              style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
#             {get_svg_defs()}
            
#             {inputs_section(data)}
            
#             {main_loop_section(data)}
            
#             {results_section(
#                 data['life'], data['fm'],
#                 data['final_a'], data['final_2c'],
#                 data['final_kr'], data['final_lr']
#             )}
#         </svg>
#         '''
    
#     def update(self):
#         """
#         Update the flowchart with current state.
        
#         Called when session or results change.
#         """
#         if self._svg_el is None:
#             return
        
#         data = self._extract_data()
#         svg = self._generate_svg(data)
#         self._svg_el.set_content(svg)










"""
Semantic Zoom Calculation Pipeline Flowchart.

Main orchestrator that combines all sections into a complete flowchart.
Blocks split into more detailed sub-blocks as you zoom in:
- 60-100%: Overview blocks with key equations
- 120-150%: Medium detail with factor breakdowns
- 180%+: Full detail with all sub-steps and warnings

Usage:
    from .flowchart import CalculationPipelineFlowchart
    
    flowchart = CalculationPipelineFlowchart(state)
"""

from typing import Optional, TYPE_CHECKING, Dict, Any
from nicegui import ui

from .styles import (
    get_head_html, get_panzoom_init_js,
    BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY
)
from .svg_utils import get_svg_defs
from .input_cards import inputs_section
from .main_loop import main_loop_section
from .results import results_section
from .layout import SVG_WIDTH, SVG_HEIGHT

if TYPE_CHECKING:
    from app.screens.fatigue.single.state import FatigueSingleState


# Weld type to material properties mapping
WELD_INFO = {
    'B': {
        'name': 'Pipe-Pipe (B)',
        'mat_set': 'PP',
        'default_sigma_y': 555,
        'default_sigma_u': 625,
        'ref_pm_ratio': 0.80,
    },
    'A': {
        'name': 'Box End (A)',
        'mat_set': 'PF',
        'default_sigma_y': 529,
        'default_sigma_u': 691,
        'ref_pm_ratio': 0.67,
    },
    'C': {
        'name': 'Pin End (C)',
        'mat_set': 'PF',
        'default_sigma_y': 529,
        'default_sigma_u': 691,
        'ref_pm_ratio': 0.67,
    },
}


class CalculationPipelineFlowchart:
    """
    Semantic zoom flowchart - blocks split into details on zoom.
    
    The flowchart shows the complete calculation pipeline:
    1. INPUTS - Geometry, Material, Environment, Loading, Initial Crack
    2. DERIVED CONSTANTS - Values computed from inputs
    3. MAIN LOOP - K calculation, FAD check, Crack growth
    4. RESULTS - Life, termination mode, final state
    """
    
    def __init__(self, state: 'FatigueSingleState'):
        self._state = state
        self._svg_el = None
        self._build_ui()
    
    def _build_ui(self):
        """Build the semantic zoom SVG with controls."""
        # Add CSS and panzoom script to head
        ui.add_head_html(get_head_html())
        
        # Extract data from state
        data = self._extract_data()
        
        # Generate complete SVG
        svg = self._generate_svg(data)
        
        # Build UI container
        with ui.element('div').classes('w-full h-full sz-wrap'):
            self._svg_el = ui.html(svg).classes('sz-svg')
            
            # Zoom controls
            with ui.element('div').classes('sz-ctrl'):
                ui.element('button').classes('sz-btn').props('id="sz-out"').text = '−'
                ui.element('span').classes('sz-level').props('id="sz-level"').text = '60%'
                ui.element('button').classes('sz-btn').props('id="sz-in"').text = '+'
                ui.element('button').classes('sz-btn').props('id="sz-reset"').text = '↺'
                ui.element('span').classes('sz-hint').props('id="sz-hint"').text = 'Zoom in for details'
            
            # Initialize panzoom
            ui.run_javascript(get_panzoom_init_js(initial_zoom=0.6))
    
    def _extract_data(self) -> Dict[str, Any]:
        """Extract all relevant data from state."""
        session = getattr(self._state, 'session', None)
        result = getattr(self._state, 'analysis', None)
        histogram = getattr(self._state, 'histogram', None)
        
        # Geometry
        od_mm = getattr(session, 'outer_diameter_mm', 323.85) if session else 323.85
        wt_mm = getattr(session, 'wall_thickness_mm', 31.75) if session else 31.75
        
        # Crack location
        crack_loc = getattr(session, 'crack_location', 'EXT') if session else 'EXT'
        
        # Weld type and material
        weld_type = getattr(session, 'weld_type', 'B') if session else 'B'
        weld = WELD_INFO.get(weld_type, WELD_INFO['B'])
        
        # Get actual material values if available
        sigma_y = weld['default_sigma_y']
        sigma_u = weld['default_sigma_u']
        kmat = 225.0
        ref_pm = weld['ref_pm_ratio']
        
        if session and hasattr(session, 'get_material'):
            try:
                mat = session.get_material()
                sigma_y = mat.yield_strength_mpa
                sigma_u = mat.ultimate_strength_mpa
                kmat = mat.kmat_mpa_sqrt_m
            except:
                pass
        
        if session and hasattr(session, 'get_ref_membrane_ratio'):
            try:
                ref_pm = session.get_ref_membrane_ratio()
            except:
                pass
        
        # Environment
        env = getattr(session, 'environment', 'MARINE') if session else 'MARINE'
        cp = getattr(session, 'cathodic_protection', '-850') if session else '-850'
        in_weld = getattr(session, 'in_weld', True) if session else True
        paris = self._get_paris_params(env, cp, in_weld)
        
        # Initial crack
        init_a = getattr(session, 'initial_a_mm', 0.5) if session else 0.5
        init_2c = getattr(session, 'initial_2c_mm', 2.0) if session else 2.0
        
        # Histogram
        cycles = '--'
        bins = '--'
        if histogram:
            if hasattr(histogram, 'total_cycles'):
                cycles = f'{histogram.total_cycles:,.0f}'
            if hasattr(histogram, 'num_bins'):
                bins = str(histogram.num_bins)
        
        depth_ft = getattr(session, 'water_depth_ft', 5000) if session else 5000
        
        # Results
        life = getattr(result, 'remaining_life_years', None) if result else None
        fm = self._get_enum(result, 'failure_mode') if result else None
        final_a = getattr(result, 'final_a_mm', None) if result else None
        final_2c = getattr(result, 'final_2c_mm', None) if result else None
        final_kr = getattr(result, 'final_Kr', None) if result else None
        final_lr = getattr(result, 'final_Lr', None) if result else None
        
        # Life color for visual indicators
        if life is None:
            life_color = GRAY
        elif life > 20:
            life_color = GREEN
        elif life > 5:
            life_color = AMBER
        else:
            life_color = RED
        
        return {
            'od_mm': od_mm,
            'wt_mm': wt_mm,
            'crack_loc': crack_loc,
            'weld_type': weld_type,
            'sigma_y': sigma_y,
            'sigma_u': sigma_u,
            'kmat': kmat,
            'ref_pm': ref_pm,
            'env': env,
            'cp': cp,
            'in_weld': in_weld,
            'paris': paris,
            'init_a': init_a,
            'init_2c': init_2c,
            'cycles': cycles,
            'bins': bins,
            'depth_ft': depth_ft,
            'life': life,
            'fm': fm,
            'final_a': final_a,
            'final_2c': final_2c,
            'final_kr': final_kr,
            'final_lr': final_lr,
            'life_color': life_color,
        }
    
    def _get_paris_params(self, env: str, cp: str, in_weld: bool) -> Dict[str, Any]:
        """Get Paris law parameters based on environment settings."""
        if env == 'AIR':
            return {
                'm1': 5.10, 'm2': 2.88, 
                'dk_th': 63, 'dk_tr': 196, 
                'severity': 'low', 
                'desc': 'Standard air'
            }
        
        # Marine environment
        if 'FREE' in str(cp).upper():
            return {
                'm1': 3.42, 'm2': 3.42, 
                'dk_th': 0, 'dk_tr': 0, 
                'severity': 'high', 
                'desc': 'Free corrosion'
            }
        elif '1100' in str(cp):
            return {
                'm1': 3.32, 'm2': 3.32, 
                'dk_th': 0, 'dk_tr': 0, 
                'severity': 'medium', 
                'desc': '-1100mV CP'
            }
        else:  # -850mV
            if in_weld:
                return {
                    'm1': 4.30, 'm2': 3.00, 
                    'dk_th': 57, 'dk_tr': 405, 
                    'severity': 'medium', 
                    'desc': '-850mV in-weld'
                }
            else:
                return {
                    'm1': 3.50, 'm2': 3.00, 
                    'dk_th': 170, 'dk_tr': 405, 
                    'severity': 'low', 
                    'desc': '-850mV parent'
                }
    
    def _get_enum(self, obj, attr: str) -> Optional[str]:
        """Get enum value as string."""
        if obj is None:
            return None
        val = getattr(obj, attr, None)
        if val is None:
            return None
        return val.value if hasattr(val, 'value') else str(val)
    
    def _generate_svg(self, data: Dict[str, Any]) -> str:
        """Generate complete SVG with all sections."""
        return f'''
        <svg viewBox="0 0 {SVG_WIDTH} {SVG_HEIGHT}" xmlns="http://www.w3.org/2000/svg" 
             style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
            {get_svg_defs()}
            
            {inputs_section(data)}
            
            {main_loop_section(data)}
            
            {results_section(
                data['life'], data['fm'],
                data['final_a'], data['final_2c'],
                data['final_kr'], data['final_lr']
            )}
        </svg>
        '''
    
    def update(self):
        """
        Update the flowchart with current state.
        
        Called when session or results change.
        """
        if self._svg_el is None:
            return
        
        data = self._extract_data()
        svg = self._generate_svg(data)
        self._svg_el.set_content(svg)