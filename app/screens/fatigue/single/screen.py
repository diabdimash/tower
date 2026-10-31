# app/screens/fatigue/single/screen.py
"""Single fatigue analysis screen."""

import logging
from typing import TYPE_CHECKING, Optional
from nicegui import ui

if TYPE_CHECKING:
    from app.app_context import AppContext

from .state import FatigueSingleState
from .handlers import FatigueSingleHandlers
from .components import (
    FatigueToolbar,
    GeometryPanel,
    MaterialPanel,
    EnvironmentPanel,
    SCFPanel,
    CrackPanel,
    ControlPanel,
    SummaryCard,
    CrackGrowthChart,
    FADChart,
    DeltaKChart,
    HistogramChart,
    HistogramSelector,
    GeometryVisualization,
    CalculationPipelineFlowchart
)
from .components.results.chart_manager import ChartManager
from .components.results.calculation_pipeline import CalculationPipelineFlowchart

logger = logging.getLogger(__name__)


def fatigue_single_screen(ctx: 'AppContext', session_id: str):
    """
    Build the single fatigue analysis screen.
    
    Args:
        ctx: Application context
        session_id: Session ID (REQUIRED - selector handles creation)
    """
    
    # Initialize state
    state = FatigueSingleState()
    
    # Load session with its latest analysis using service API
    service = ctx.fatigue_service
    session_with_analysis = service.get_session_with_analysis(session_id)
    
    if session_with_analysis is None or session_with_analysis.session is None:
        ui.label('ERROR: Session not found').classes('text-red text-xl')
        ui.label(f'session_id: {session_id}')
        return
    
    # Hydrate state from session data
    state.hydrate(session_with_analysis)
    logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
    # Initialize handlers
    handlers = FatigueSingleHandlers(ctx, state)
    handlers._ui_updating = True  # Prevent events during UI build
    
    # Create chart manager (before building UI)
    chart_manager = ChartManager(state)
    state.components['chart_manager'] = chart_manager
    

    ui.add_head_html('''
    <style>
        html, body,
        body > div,
        .q-page,
        .nicegui-content {
            background-color: #ffffff  !important;  /* Tailwind gray-50 */
        }
                                  
        /* Reset body margin - CRITICAL */
        html, body {
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            height: 100vh;
        }
        
        /* ===============================================================
        MAIN CONTAINER - RESPONSIVE PADDING
        =============================================================== */
        
        .main-container {
            height: 100vh !important;
            max-height: 100vh !important;
            overflow: hidden !important;
            box-sizing: border-box !important;
            padding: 1px 16px 1px 16px;
                     
        }
        
        @media (min-width: 1800px) {
            .main-container {
                padding: 12px 32px 16px 32px;
            }
        }
        
        @media (min-width: 2400px) {
            .main-container {
                padding: 12px 48px 24px 48px;
            }
        }
        
        @media (min-width: 3000px) {
            .main-container {
                padding: 32px 64px;
            }
        }
        
        @media (max-width: 1400px) {
            .main-container {
                padding: 12px 16px;
            }
        }

        /* ===============================================================
        PANEL WIDTHS - RESPONSIVE
        =============================================================== */
        
        :root {
            --left-panel-width: 320px;
            --right-panel-width: 288px;
            --main-padding-x: 16px;
            --panel-gap: 30px;
            --toggle-width: 10px;
        }
        
        @media (max-width: 1400px) {
            :root {
                --left-panel-width: 280px;
                --right-panel-width: 260px;
                --main-padding-x: 16px;
                --panel-gap: 32px;
            }
        }
        
        @media (min-width: 1801px) {
            :root {
                --left-panel-width: 360px;
                --right-panel-width: 320px;
                --main-padding-x: 32px;
                --panel-gap: 40px;
            }
        }
        
        @media (max-width: 1200px) {
            :root {
                --left-panel-width: 260px;
                --right-panel-width: 240px;
            }
        }
        
        @media (min-width: 2400px) {
            :root {
                --main-padding-x: 48px;  /* ADD THIS */
                --panel-gap: 44px;
            }
        }

        @media (min-width: 3000px) {
            :root {
                --main-padding-x: 64px;  /* ADD THIS */
                --panel-gap: 48px;
            }
        }

        @media (max-width: 1200px) {
            :root {
                --left-panel-width: 260px;
                --right-panel-width: 240px;
                --main-padding-x: 16px;  /* ADD THIS */
                --panel-gap: 32px;
            }
        }
                     
        /* ===============================================================
        PANEL STYLES
        =============================================================== */
        
        .panel-left {
            width: var(--left-panel-width);
            flex-shrink: 0;
            transition: width 0.3s ease, margin 0.3s ease;
        }
        
        .panel-right {
            width: var(--right-panel-width);
            flex-shrink: 0;
            transition: width 0.3s ease, margin 0.3s ease;
        }
        
        .panel-left.collapsed {
            width: 0 !important;
            overflow: hidden;
            border: none !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        .panel-right.collapsed {
            width: 0 !important;
            overflow: hidden;
            border: none !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        /* ===============================================================
        TOGGLE BUTTONS
        =============================================================== */
        
        :root {
            --left-panel-width: 320px;
            --right-panel-width: 288px;
            --main-padding-x: 16px;
            --panel-gap: 25px;
            --toggle-width: 14px;
            --toggle-adjust: 8px;  /* Fine-tune offset */
        }

        .panel-toggle {
            position: fixed;
            top: 50%;
            transform: translateY(-50%);
            z-index: 1000;
            width: var(--toggle-width);
            height: 48px;
            background: white;
            border: 1px solid #e2e8f0;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 10px;
            color: #94a3b8;
            transition: left 0.3s ease, right 0.3s ease;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
            border-radius: 4px;
        }

        .panel-toggle:hover {
            background: #f8fafc;
            color: #475569;
            box-shadow: 0 2px 4px rgba(0,0,0,0.12);
        }

        /* Left toggle */
        .panel-toggle-left {
            left: calc(var(--main-padding-x) + var(--left-panel-width) + var(--toggle-adjust));
        }

        .panel-toggle-left.collapsed {
            left: calc(var(--main-padding-x) + var(--toggle-adjust));
        }

        /* Right toggle */
        .panel-toggle-right {
            right: calc(var(--main-padding-x) + var(--right-panel-width) + var(--toggle-adjust));
        }

        .panel-toggle-right.collapsed {
            right: calc(var(--main-padding-x) + var(--toggle-adjust));
        }
        
        /* ===============================================================
        THIN SCROLLBAR
        =============================================================== */
                
        .thin-scrollbar {
            scrollbar-width: thin;
            scrollbar-color: #d1d5db transparent;
        }
        
        .thin-scrollbar::-webkit-scrollbar {
            width: 3px;
        }
        
        .thin-scrollbar::-webkit-scrollbar-track {
            background: transparent;
        }
        
        .thin-scrollbar::-webkit-scrollbar-thumb {
            background-color: #d1d5db;
            border-radius: 3px;
        }
        
        .thin-scrollbar::-webkit-scrollbar-thumb:hover {
            background-color: #9ca3af;
        }
                     
        :root {
            --toggle-adjust: 20px;  /* Default - center of 36px gap with 20px toggle */
        }

        @media (max-width: 1400px) {
            :root {
                --toggle-adjust: 30px;  /* center of 32px gap */
            }
        }

        @media (min-width: 1801px) {
            :root {
                --toggle-adjust: 30px;  /* center of 40px gap */
            }
        }

        @media (min-width: 2400px) {
            :root {
                --panel-gap: 30px;
                --toggle-width: 20px;
                --toggle-adjust: 51px;  /* center of 44px gap */
            }
        }

        @media (min-width: 3000px) {
            :root {
                --toggle-adjust: 14px;  /* center of 48px gap */
            }
        }

         /* ===============================================================
        GEOMETRY VISUALIZATION - RESPONSIVE HEADER
        =============================================================== */

        /* Header row */
        .geom-header {
            margin-left: 0;
            gap: 8px;
        }

        /* Badges */
        .geom-badge {
            font-size: 9px;
            padding: 2px 8px;
            border-radius: 9999px;
        }

        /* Controls pill */
        .geom-controls-pill {
            padding: 4px 8px;
            gap: 4px;
        }

        .geom-slider {
            width: 40px;
        }

        .geom-year {
            font-size: 9px;
        }

        .geom-speed {
            font-size: 9px;
            min-width: 20px;
        }

        /* Medium screens (1800px+) */
        @media (min-width: 1800px) {
            .geom-header {
                margin-left: 0;
                gap: 12px;
            }
            
            .geom-badge {
                font-size: 11px;
                padding: 4px 12px;
            }
            
            .geom-controls-pill {
                padding: 6px 12px;
                gap: 6px;
            }
            
            .geom-slider {
                width: 60px;
            }
            
            .geom-year {
                font-size: 11px;
            }
            
            .geom-speed {
                font-size: 10px;
                min-width: 24px;
            }
        }

        /* Large screens (2400px+) */
        @media (min-width: 2400px) {
            .geom-header {
                margin-left: 0;
                gap: 16px;
            }
            
            .geom-badge {
                font-size: 13px;
                padding: 6px 16px;
            }
            
            .geom-controls-pill {
                padding: 8px 16px;
                gap: 8px;
            }
            
            .geom-slider {
                width: 80px;
            }
            
            .geom-year {
                font-size: 12px;
            }
            
            .geom-speed {
                font-size: 11px;
                min-width: 28px;
            }
        }

        /* ===============================================================
        CRACK GROWTH TAB - FOCUS BUTTONS
        =============================================================== */

        .crack-chart-section,
        .crack-geom-section {
            transition: height 0.3s ease;
        }

        .crack-chart-section > .q-btn,
        .crack-geom-section > .q-btn {
            opacity: 0;
            transition: opacity 0.2s ease;
        }

        .crack-chart-section:hover > .q-btn,
        .crack-geom-section:hover > .q-btn {
            opacity: 1;
        }
        
        .invisible-scrollbar {
            scrollbar-width: none;           /* Firefox */
            -ms-overflow-style: none;        /* IE/Edge */
        }

        .invisible-scrollbar::-webkit-scrollbar {
            display: none;                   /* Chrome/Safari/Opera */
        }
                     
    </style>
    ''')
    
    # ===========================================================================
    # REFS FOR TOGGLE FUNCTIONALITY
    # ===========================================================================
    
    left_panel_ref = None
    right_panel_ref = None
    left_toggle_ref = None
    right_toggle_ref = None
    viz_tabs_ref = None
    crack_tab_ref = None
    panel_states = {'left': True, 'right': True}
    

    # Main layout with padding
    with ui.column().classes('w-full gap-3 bg-white main-container'):
        # Toolbar
        toolbar = FatigueToolbar(state, handlers)
        state.components['toolbar'] = toolbar
        
        with ui.row().classes('w-full flex-grow').style('overflow: hidden; min-height: 0; gap: var(--panel-gap);'):
            
            # ===================================================================
            # LEFT PANEL - Input cards
            # ===================================================================
            with ui.element('div').classes('panel-left h-full overflow-y-auto invisible-scrollbar').style('padding-right: 4px;') as left_panel:
                left_panel_ref = left_panel
                with ui.column().classes('w-full gap-3'):
                    
                    # Histogram + Water Depth
                    histogram_selector = HistogramSelector(
                        histogram_loader=ctx.fatigue_service._histogram_loader,
                        initial_path=state.session.histogram_dataset_id if state.session else None,
                        initial_depth=int(state.session.water_depth_ft) if state.session else 5000,
                        expanded=state.expanded_panels.get('histogram', True),
                        on_path_change=handlers.on_histogram_path_change,
                        on_depth_change=handlers.on_depth_change,
                        on_validation=handlers.on_histogram_validation,
                        on_toggle=lambda e: handlers.on_panel_expand('histogram', e)
                    )
                    state.components['histogram_selector'] = histogram_selector
                    state.components['depth_select'] = histogram_selector.depth_select
                    
                    # Input panels
                    state.components['geometry_panel'] = GeometryPanel(state, handlers)
                    state.components['crack_panel'] = CrackPanel(state, handlers)
                    state.components['environment_panel'] = EnvironmentPanel(state, handlers)
                    state.components['material_panel'] = MaterialPanel(state, handlers)
                    state.components['scf_panel'] = SCFPanel(state, handlers)
                    state.components['control_panel'] = ControlPanel(state, handlers)
            
            # ===================================================================
            # CENTER PANEL - Visualizations
            # ===================================================================
            with ui.card().classes('h-full bg-white rounded-lg border border-gray-200').props('flat').style('flex: 1 1 0; min-width: 0; overflow: hidden; padding: 0; margin: 0;'):
                with ui.column().classes('w-full h-full gap-0'):
                    with ui.tabs().classes('w-full shrink-0') as viz_tabs:
                        viz_tabs_ref = viz_tabs
                        pipeline_tab = ui.tab('Pipeline', icon='account_tree')
                        crack_tab = ui.tab('Crack Growth', icon='show_chart')
                        crack_tab_ref = crack_tab
                        fad_tab = ui.tab('FAD', icon='radar')
                        dk_tab = ui.tab('ΔK', icon='trending_up')
                        hist_tab = ui.tab('Histogram', icon='bar_chart')
                    
                    with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow overflow-hidden').props('keep-alive'):
                        # Pipeline tab
                        with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
                            pipeline = CalculationPipelineFlowchart(state)
                            state.components['pipeline'] = pipeline
                        

                        with ui.tab_panel(crack_tab).classes('pt-2 px-2 pb-2 h-full overflow-hidden'):
                            # State for focus mode
                            focus_state = {'focused': None}  # None, 'chart', or 'geom'
                            
                            with ui.column().classes('w-full h-full gap-2') as crack_container:
                                
                                # Chart section
                                with ui.element('div').classes('w-full relative crack-chart-section').style('height: 55%; min-height: 0; transition: height 0.3s ease;') as chart_section:
                                    # Focus button - top right corner
                                    chart_focus_btn = ui.button(icon='fullscreen', on_click=lambda: toggle_focus('chart')) \
                                        .props('flat dense round size=xs') \
                                        .classes('absolute top-1 right-1 z-10 text-gray-400 hover:text-gray-600 bg-white/80')
                                    
                                    crack_chart = CrackGrowthChart()
                                    state.components['crack_growth_chart'] = crack_chart
                                    chart_manager.register_chart('crack_growth', crack_chart)
                                
                                # Geometry section
                                with ui.element('div').classes('w-full relative crack-geom-section').style('height: 45%; min-height: 0; transition: height 0.3s ease;') as geom_section:
                                    # Focus button - top right corner
                                    geom_focus_btn = ui.button(icon='fullscreen', on_click=lambda: toggle_focus('geom')) \
                                        .props('flat dense round size=xs') \
                                        .classes('absolute top-1 right-1 z-10 text-gray-400 hover:text-gray-600 bg-white/80')
                                    
                                    geom_viz = GeometryVisualization()
                                    state.components['geometry_viz'] = geom_viz
                                    chart_manager.register_chart('geometry', geom_viz)
                            
                            def toggle_focus(target: str):
                                """Toggle focus between chart and geometry."""
                                if focus_state['focused'] == target:
                                    # Unfocus - return to default
                                    focus_state['focused'] = None
                                    chart_section.style('height: 55%;')
                                    geom_section.style('height: 45%;')
                                    chart_focus_btn.props('icon=fullscreen')
                                    geom_focus_btn.props('icon=fullscreen')
                                else:
                                    # Focus on target
                                    focus_state['focused'] = target
                                    if target == 'chart':
                                        chart_section.style('height: 85%;')
                                        geom_section.style('height: 15%;')
                                        chart_focus_btn.props('icon=fullscreen_exit')
                                        geom_focus_btn.props('icon=fullscreen')
                                    else:
                                        chart_section.style('height: 15%;')
                                        geom_section.style('height: 85%;')
                                        chart_focus_btn.props('icon=fullscreen')
                                        geom_focus_btn.props('icon=fullscreen_exit')
                        
                        with ui.tab_panel(fad_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                            fad_chart = FADChart()
                            state.components['fad_chart'] = fad_chart
                            chart_manager.register_chart('fad', fad_chart)
                        
                        with ui.tab_panel(dk_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                            dk_chart = DeltaKChart()
                            state.components['delta_k_chart'] = dk_chart
                            chart_manager.register_chart('delta_k', dk_chart)
                        
                        with ui.tab_panel(hist_tab).classes('pt-6 px-2 pb-2 h-full overflow-hidden'):
                            hist_chart = HistogramChart()
                            state.components['histogram_chart'] = hist_chart
                            chart_manager.register_chart('histogram', hist_chart)

            # ===================================================================
            # RIGHT PANEL - Results summary
            # ===================================================================
            with ui.element('div').classes('panel-right h-full overflow-y-auto thin-scrollbar').style('padding-left: 4px;') as right_panel:
                right_panel_ref = right_panel
                with ui.column().classes('w-full gap-3'):
                    state.components['summary_card'] = SummaryCard(state)
    
    # ===========================================================================
    # TOGGLE BUTTONS (fixed position, outside main layout)
    # ===========================================================================
    
    with ui.element('div').classes('panel-toggle panel-toggle-left') as left_toggle:
        left_toggle_ref = left_toggle
        ui.html('◀')
        left_toggle.on('click', lambda: toggle_left())
    
    with ui.element('div').classes('panel-toggle panel-toggle-right') as right_toggle:
        right_toggle_ref = right_toggle
        ui.html('▶')
        right_toggle.on('click', lambda: toggle_right())
    
    # ===========================================================================
    # TOGGLE FUNCTIONS
    # ===========================================================================
    
    def toggle_left():
        nonlocal panel_states
        panel_states['left'] = not panel_states['left']
        
        if panel_states['left']:
            left_panel_ref.classes(remove='collapsed')
            left_toggle_ref.classes(remove='collapsed')
            ui.run_javascript("document.querySelector('.panel-toggle-left').innerHTML = '◀'")
        else:
            left_panel_ref.classes(add='collapsed')
            left_toggle_ref.classes(add='collapsed')
            ui.run_javascript("document.querySelector('.panel-toggle-left').innerHTML = '▶'")
    
    def toggle_right():
        nonlocal panel_states
        panel_states['right'] = not panel_states['right']
        
        if panel_states['right']:
            right_panel_ref.classes(remove='collapsed')
            right_toggle_ref.classes(remove='collapsed')
            ui.run_javascript("document.querySelector('.panel-toggle-right').innerHTML = '▶'")
        else:
            right_panel_ref.classes(add='collapsed')
            right_toggle_ref.classes(add='collapsed')
            ui.run_javascript("document.querySelector('.panel-toggle-right').innerHTML = '◀'")
    
    # ===========================================================================
    # DELAYED INITIALIZATION
    # ===========================================================================
    
    def _init_complete():
        """Initialize UI state after build is complete."""
        handlers._update_ui_for_selections()
        handlers._ui_updating = False
        
        if state.histogram_path:
            handlers._load_histogram()
        
        if state.has_result:
            def _update_all_charts():
                chart_manager.update_all(immediate=True)
                summary = state.components.get('summary_card')
                if summary:
                    summary.refresh()
            ui.timer(0.3, _update_all_charts, once=True)
        
        # Switch to Crack Growth tab after panzoom initializes
        def _switch_to_crack_tab():
            viz_tabs_ref.set_value(crack_tab_ref)
        ui.timer(0.5, _switch_to_crack_tab, once=True)
    
    ui.timer(0.2, _init_complete, once=True)
