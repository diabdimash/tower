# # app/screens/fatigue/single/screen.py
# """
# Single fatigue analysis screen.

# Layout-only file - all logic is in handlers.py.
# """

# from typing import Optional, TYPE_CHECKING
# from nicegui import ui
# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
# )

# from .components.histogram_selector import HistogramSelector
# from .components.session_selector import SessionSelector

# def fatigue_single_screen(ctx: 'AppContext', session_id: Optional[str] = None):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Optional existing session to load
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load existing session if provided
#     if session_id:
#         config = ctx.fatigue_engine.service.get_session_config(session_id)
#         if config:
#             state.session_id = session_id
#             state.config = config
#             # Load session name
#             session = ctx.fatigue_engine.service.get_session(session_id)
#             if session:
#                 state.session_name = session.get('name', 'Fatigue Analysis')
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.column().classes('w-80 h-full border-r overflow-y-auto p-2 gap-1'):
#                 # # Histogram loader
#                 # with ui.card().classes('w-full'):
#                 #     ui.label('Histogram Data').classes('font-bold')
#                 #     with ui.row().classes('w-full items-center gap-2'):
#                 #         hist_input = ui.input(
#                 #             placeholder='Path to histogram folder...',
#                 #             value=state.histogram_path or ''
#                 #         ).classes('flex-grow')
#                 #         ui.button(icon='folder_open', on_click=lambda: handlers.on_load_histogram(hist_input.value)).props('flat dense')
#                 # Histogram folder selector (NEW - replaces old card)
#                 histogram_selector = HistogramSelector(
#                     histogram_loader=ctx.fatigue_engine._histogram_loader,
#                     initial_path=state.config.histogram_dataset_id,
#                     on_path_change=handlers.on_histogram_path_change,
#                     on_validation=handlers.on_histogram_validation
#                 )
#                 state.components['histogram_selector'] = histogram_selector
                
#                 # Water depth selector (NEW)
#                 with ui.card().classes('w-full'):
#                     ui.label('Water Depth').classes('font-medium text-sm')
                    
#                     # Get available depths if histogram path is set
#                     initial_depths = [1000, 3000, 5000, 7000]  # Default options
#                     if state.config.histogram_dataset_id:
#                         from pathlib import Path
#                         available = ctx.fatigue_engine._histogram_loader.get_available_depths(
#                             Path(state.config.histogram_dataset_id)
#                         )
#                         if available:
#                             initial_depths = available
                    
#                     depth_select = ui.select(
#                         options=initial_depths,
#                         value=int(state.config.water_depth_ft),
#                         on_change=lambda e: handlers.on_depth_change(e.value)
#                     ).classes('w-full').props('dense outlined')
#                     state.components['depth_select'] = depth_select
                
#                 # Input panels
#                 state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                 state.components['material_panel'] = MaterialPanel(state, handlers)
#                 state.components['crack_panel'] = CrackPanel(state, handlers)
#                 state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                 state.components['scf_panel'] = SCFPanel(state, handlers)
#                 state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow'):
#                     with ui.tab_panel(crack_tab).classes('p-2'):
#                         state.components['crack_growth_chart'] = CrackGrowthChart()
                    
#                     with ui.tab_panel(fad_tab).classes('p-2'):
#                         state.components['fad_chart'] = FADChart()
                    
#                     with ui.tab_panel(dk_tab).classes('p-2'):
#                         state.components['delta_k_chart'] = DeltaKChart()
                    
#                     with ui.tab_panel(hist_tab).classes('p-2'):
#                         state.components['histogram_chart'] = HistogramChart()
            
#             # Right panel - Results summary
#             with ui.column().classes('w-72 h-full border-l overflow-y-auto p-2'):
#                 state.components['summary_card'] = SummaryCard(state)


# def register_fatigue_single_screen(app, ctx: 'AppContext'):
#     """Register the fatigue single screen with the app."""
    
#     @ui.page('/fatigue')
#     def fatigue_page():
#         fatigue_single_screen(ctx)



# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
# )


# def fatigue_single_screen(ctx: 'AppContext', session_id: str, joint_id: Optional[str] = None):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Verify session exists
#     session = ctx.fatigue_engine.service.get_session(session_id)
#     if not session:
#         ui.notify('Session not found', type='negative')
#         ui.navigate.to('/fatigue')
#         return
    
#     # Initialize state
#     state = FatigueSingleState()
#     state.session_id = session_id
#     state.session_name = session.get('name', 'Fatigue Analysis')
    
#     # Load session config
#     config = ctx.fatigue_engine.service.get_session_config(session_id)
#     if config:
#         state.config = config
#         state.histogram_path = config.histogram_dataset_id
    
#     if joint_id:
#         joint_def = ctx.fatigue_engine.service.get_joint_definition(joint_id)
#         if joint_def:
#             state.joint = joint_def
#             state.joint_db_id = joint_id
#             ui.notify(f'Loaded joint: {joint_def.joint_id}', type='info')
            
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
    
#     # Main layout (rest stays the same as your _build_analysis_ui)
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_engine._histogram_loader,
#                         initial_path=state.config.histogram_dataset_id if state.config else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.config and state.config.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_engine._histogram_loader.get_available_depths(
#                                 Path(state.config.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.config.water_depth_ft) if state.config else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow'):
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         state.components['crack_growth_chart'] = CrackGrowthChart()
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         state.components['fad_chart'] = FADChart()
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         state.components['delta_k_chart'] = DeltaKChart()
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         state.components['histogram_chart'] = HistogramChart()
            
#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)


# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
# )

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str, joint_id: Optional[str] = None):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#         joint_id: Optional specific joint to load (for batch->single navigation)
#     """
#     print(f"=== SCREEN LOADING: session_id={session_id} ===")
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load full session data using new hydration method
#     session_data = ctx.fatigue_engine.service.load_full_session(session_id)
#     print(f"=== SESSION DATA: {session_data is not None} ===")
#     if not session_data:
#         print(f"=== SESSION NOT FOUND - REDIRECTING ===")
#         ui.notify('Session not found', type='negative')
#         ui.navigate.to('/fatigue')
#         return
    
#     # Hydrate state from session data
#     state.hydrate_from_session(session_data)
#     logger.info(f"Loaded session {session_id} with {session_data.total_joints} joints")
    
#     # If specific joint requested (e.g., from batch mode), load it
#     if joint_id:
#         joint_with_result = ctx.fatigue_engine.service.get_joint_with_result(joint_id)
#         if joint_with_result:
#             state.hydrate_joint(joint_with_result)
#             ui.notify(f'Loaded joint: {joint_with_result.joint_id}', type='info')
#             logger.info(f"Loaded specific joint {joint_id}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     # handlers._ui_updating = True

#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_engine._histogram_loader,
#                         initial_path=state.config.histogram_dataset_id if state.config else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.config and state.config.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_engine._histogram_loader.get_available_depths(
#                                 Path(state.config.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.config.water_depth_ft) if state.config else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow').props('keep-alive'):
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         state.components['crack_growth_chart'] = CrackGrowthChart()
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         state.components['fad_chart'] = FADChart()
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         state.components['delta_k_chart'] = DeltaKChart()
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         state.components['histogram_chart'] = HistogramChart()
            
#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # If we have results from hydration, update charts
#     # if state.has_result and state.result:
#     #     ui.timer(0.2, lambda: _update_charts_from_result(state, handlers), once=True)
    
#     # ui.timer(0.3, lambda: handlers._update_ui_for_selections(), once=True)
#     # Initialize UI state after build complete
#     def _init_complete():
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False
    
#     ui.timer(0.3, _init_complete, once=True)


# def _update_charts_from_result(state: FatigueSingleState, handlers: FatigueSingleHandlers):
#     """Update charts with loaded result data."""
#     if not state.has_result or not state.result:
#         return
    
#     try:
#         handlers._update_charts_with_result(state.result)
#         logger.info("Updated charts from loaded result")
#     except Exception as e:
#         logger.warning(f"Failed to update charts: {e}")









# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
# )

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str, joint_id: Optional[str] = None):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#         joint_id: Optional specific joint to load (for batch->single navigation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load full session data using hydration method
#     session_data = ctx.fatigue_engine.service.load_full_session(session_id)
    
#     if not session_data:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate_from_session(session_data)
#     logger.info(f"Loaded session {session_id} with {session_data.total_joints} joints")
    
#     # If specific joint requested (e.g., from batch mode), load it
#     if joint_id:
#         joint_with_result = ctx.fatigue_engine.service.get_joint_with_result(joint_id)
#         if joint_with_result:
#             state.hydrate_joint(joint_with_result)
#             ui.notify(f'Loaded joint: {joint_with_result.joint_id}', type='info')
#             logger.info(f"Loaded specific joint {joint_id}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_engine._histogram_loader,
#                         initial_path=state.config.histogram_dataset_id if state.config else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.config and state.config.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_engine._histogram_loader.get_available_depths(
#                                 Path(state.config.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.config.water_depth_ft) if state.config else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow').props('keep-alive'):
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         state.components['crack_growth_chart'] = CrackGrowthChart()
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         state.components['fad_chart'] = FADChart()
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         state.components['delta_k_chart'] = DeltaKChart()
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         state.components['histogram_chart'] = HistogramChart()
            
#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _safe_chart_update():
#         """Update charts only if they're ready."""
#         if not state.has_result or not state.result:
#             return
        
#         # Check if chart component exists and is ready
#         chart = state.components.get('crack_growth_chart')
#         if chart is None:
#             logger.warning("Charts not ready yet, skipping update")
#             return
        
#         try:
#             handlers._update_charts_with_result(state.result)
#             logger.info("Updated charts from loaded result")
#         except Exception as e:
#             logger.warning(f"Failed to update charts: {e}")
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
    
#     # Schedule delayed initialization
#     # if state.has_result and state.result:
#     #     ui.timer(0.5, _safe_chart_update, once=True)  # Charts need more time
    
#     ui.timer(0.3, _init_complete, once=True)  # UI state init



# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
# )

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.session and state.session.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                                 Path(state.session.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.session.water_depth_ft) if state.session else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow').props('keep-alive'):
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         state.components['crack_growth_chart'] = CrackGrowthChart()
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         state.components['fad_chart'] = FADChart()
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         state.components['delta_k_chart'] = DeltaKChart()
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         state.components['histogram_chart'] = HistogramChart()
            
#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _safe_chart_update():
#         """Update charts only if they're ready."""
#         if not state.has_result or state.analysis is None:
#             return
        
#         # Check if chart component exists and is ready
#         chart = state.components.get('crack_growth_chart')
#         if chart is None:
#             logger.warning("Charts not ready yet, skipping update")
#             return
        
#         try:
#             handlers._update_charts_with_analysis(state.analysis)
#             logger.info("Updated charts from loaded analysis")
#         except Exception as e:
#             logger.warning(f"Failed to update charts: {e}")
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
        
#         # Update charts if we have results
#         # if state.has_result:
#         #     _safe_chart_update()
#         if state.has_result:
#             ui.timer(0.5, lambda: chart_manager.update_all(), once=True)
    
#     ui.timer(0.3, _init_complete, once=True)  # UI state init











# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
#     GeometryVisualization
# )
# from .components.results.chart_manager import ChartManager
# from .components.results.calculation_pipeline import CalculationPipelineFlowchart

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Create chart manager (before building UI)
#     chart_manager = ChartManager(state)
#     state.components['chart_manager'] = chart_manager
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.session and state.session.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                                 Path(state.session.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.session.water_depth_ft) if state.session else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 # pipeline = CalculationPipelineFlowchart(state)
#                 # # pipeline.build()  # <-- Add this line!
#                 # state.components['pipeline'] = pipeline

#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
#                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
                
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow').style('height: 45%').props('keep-alive'):
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         crack_chart = CrackGrowthChart()
#                         state.components['crack_growth_chart'] = crack_chart
#                         chart_manager.register_chart('crack_growth', crack_chart)
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         fad_chart = FADChart()
#                         state.components['fad_chart'] = fad_chart
#                         chart_manager.register_chart('fad', fad_chart)
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         dk_chart = DeltaKChart()
#                         state.components['delta_k_chart'] = dk_chart
#                         chart_manager.register_chart('delta_k', dk_chart)
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         hist_chart = HistogramChart()
#                         state.components['histogram_chart'] = hist_chart
#                         chart_manager.register_chart('histogram', hist_chart)
                    
#                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
#                         pipeline = CalculationPipelineFlowchart(state) 
#                         state.components['pipeline'] = pipeline

#                 with ui.card().classes('w-full mx-2 mb-2').style('height: 42%'):
#                     geom_viz = GeometryVisualization()
#                     state.components['geometry_viz'] = geom_viz
#                     chart_manager.register_chart('geometry', geom_viz)

#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
        
#         if state.histogram_path:
#             handlers._load_histogram()
#         # # Update histogram chart if we have histogram loaded
#         # if state.histogram:
#         #     chart_manager.update_histogram(state.histogram)
        
#         # Update result charts if we have existing results
#         # Use delayed update to ensure UI is fully ready
#         if state.has_result:
#             ui.timer(0.3, lambda: chart_manager.update_all(immediate=True), once=True)
    
#     ui.timer(0.2, _init_complete, once=True)





# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
#     GeometryVisualization,
#     CalculationPipelineFlowchart
# )
# from .components.results.chart_manager import ChartManager
# from .components.results.calculation_pipeline import CalculationPipelineFlowchart

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Create chart manager (before building UI)
#     chart_manager = ChartManager(state)
#     state.components['chart_manager'] = chart_manager
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             with ui.scroll_area().classes('w-80 shrink-0 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.session and state.session.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                                 Path(state.session.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.session.water_depth_ft) if state.session else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations (with Pipeline as a tab)
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow').props('keep-alive'):
#                     # Pipeline tab - full height
#                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
#                         pipeline = CalculationPipelineFlowchart(state)
#                         state.components['pipeline'] = pipeline
                    
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         crack_chart = CrackGrowthChart()
#                         state.components['crack_growth_chart'] = crack_chart
#                         chart_manager.register_chart('crack_growth', crack_chart)
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         fad_chart = FADChart()
#                         state.components['fad_chart'] = fad_chart
#                         chart_manager.register_chart('fad', fad_chart)
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         dk_chart = DeltaKChart()
#                         state.components['delta_k_chart'] = dk_chart
#                         chart_manager.register_chart('delta_k', dk_chart)
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         hist_chart = HistogramChart()
#                         state.components['histogram_chart'] = hist_chart
#                         chart_manager.register_chart('histogram', hist_chart)

#                 with ui.card().classes('w-full mx-2 mb-2').style('height: 35%'):
#                     geom_viz = GeometryVisualization()
#                     state.components['geometry_viz'] = geom_viz
#                     chart_manager.register_chart('geometry', geom_viz)

#             # Right panel - Results summary
#             with ui.scroll_area().classes('w-72 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
        
#         if state.histogram_path:
#             handlers._load_histogram()
        
#         # Update result charts if we have existing results
#         # if state.has_result:
#         #     ui.timer(0.3, lambda: chart_manager.update_all(immediate=True), once=True)
#         if state.has_result:
#             ui.timer(0.3, lambda: (
#                 chart_manager.update_all(immediate=True),
#                 state.components['summary_card'].refresh()  # <-- Add this
#             ), once=True)
    
#     ui.timer(0.2, _init_complete, once=True)



# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
#     GeometryVisualization,
#     CalculationPipelineFlowchart
# )
# from .components.results.chart_manager import ChartManager
# from .components.results.calculation_pipeline import CalculationPipelineFlowchart

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Create chart manager (before building UI)
#     chart_manager = ChartManager(state)
#     state.components['chart_manager'] = chart_manager
    
#     # Main layout
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area - USE CSS GRID instead of flexbox
#         # grid-template-columns: 320px (left) | 1fr (center) | 288px (right)
#         with ui.element('div').classes('w-full flex-grow overflow-hidden').style(
#             'display: grid; grid-template-columns: 320px 1fr 288px; gap: 0;'
#         ):
            
#             # =======================================================================
#             # LEFT PANEL - Inputs (scrollable)
#             # =======================================================================
#             with ui.scroll_area().classes('h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.session and state.session.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                                 Path(state.session.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.session.water_depth_ft) if state.session else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # =======================================================================
#             # CENTER PANEL - Visualizations (with Pipeline as a tab)
#             # =======================================================================
#             with ui.column().classes('h-full overflow-hidden').style('min-width: 0'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow overflow-hidden').props('keep-alive'):
#                     # Pipeline tab - full height
#                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
#                         pipeline = CalculationPipelineFlowchart(state)
#                         state.components['pipeline'] = pipeline
                    
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full overflow-hidden'):
#                         crack_chart = CrackGrowthChart()
#                         state.components['crack_growth_chart'] = crack_chart
#                         chart_manager.register_chart('crack_growth', crack_chart)
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full overflow-hidden'):
#                         fad_chart = FADChart()
#                         state.components['fad_chart'] = fad_chart
#                         chart_manager.register_chart('fad', fad_chart)
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full overflow-hidden'):
#                         dk_chart = DeltaKChart()
#                         state.components['delta_k_chart'] = dk_chart
#                         chart_manager.register_chart('delta_k', dk_chart)
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full overflow-hidden'):
#                         hist_chart = HistogramChart()
#                         state.components['histogram_chart'] = hist_chart
#                         chart_manager.register_chart('histogram', hist_chart)

#                 with ui.card().classes('w-full mx-2 mb-2').style('height: 35%'):
#                     geom_viz = GeometryVisualization()
#                     state.components['geometry_viz'] = geom_viz
#                     chart_manager.register_chart('geometry', geom_viz)

#             # =======================================================================
#             # RIGHT PANEL - Results summary
#             # =======================================================================
#             with ui.scroll_area().classes('h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
        
#         if state.histogram_path:
#             handlers._load_histogram()
        
#         # Update result charts if we have existing results
#         if state.has_result:
#             def _update_all_charts():
#                 chart_manager.update_all(immediate=True)
#                 # Safely refresh summary card
#                 summary = state.components.get('summary_card')
#                 if summary:
#                     summary.refresh()
#             ui.timer(0.3, _update_all_charts, once=True)
    
#     ui.timer(0.2, _init_complete, once=True)














# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
#     GeometryVisualization,
#     CalculationPipelineFlowchart
# )
# from .components.results.chart_manager import ChartManager
# from .components.results.calculation_pipeline import CalculationPipelineFlowchart

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Create chart manager (before building UI)
#     chart_manager = ChartManager(state)
#     state.components['chart_manager'] = chart_manager
    
#     # Main layout (added p-4 for padding from sides)
#     with ui.column().classes('w-full h-screen p-4'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area (ORIGINAL structure)
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - Inputs (scrollable)
#             # Added shrink-0 to prevent shrinking
#             with ui.scroll_area().classes('w-80 shrink-0 h-full border-r'):
#                 with ui.column().classes('w-full p-2 gap-2'):
                    
#                     # Histogram folder selector
#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_validation=handlers.on_histogram_validation
#                     )
#                     state.components['histogram_selector'] = histogram_selector
                    
#                     # Water depth selector
#                     with ui.card().classes('w-full'):
#                         ui.label('Water Depth').classes('font-medium text-sm')
                        
#                         initial_depths = [1000, 3000, 5000, 7000]
#                         if state.session and state.session.histogram_dataset_id:
#                             from pathlib import Path
#                             available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                                 Path(state.session.histogram_dataset_id)
#                             )
#                             if available:
#                                 initial_depths = available
                        
#                         depth_select = ui.select(
#                             options=initial_depths,
#                             value=int(state.session.water_depth_ft) if state.session else 5000,
#                             on_change=lambda e: handlers.on_depth_change(e.value)
#                         ).classes('w-full').props('dense outlined')
#                         state.components['depth_select'] = depth_select
                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # Center panel - Visualizations (with Pipeline as a tab)
#             # Added min-width: 0 to prevent ECharts from pushing right panel off
#             with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 # Changed default to crack_tab
#                 with ui.tab_panels(viz_tabs, value=crack_tab).classes('w-full flex-grow').props('keep-alive'):
#                     # Pipeline tab - full height (EXACT same as original)
#                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
#                         pipeline = CalculationPipelineFlowchart(state)
#                         state.components['pipeline'] = pipeline
                    
#                     # Crack Growth tab - side by side with geometry
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full'):
#                         with ui.row().classes('w-full h-full gap-2'):
#                             # Crack Growth Chart (60%)
#                             with ui.card().classes('h-full').style('flex: 3; min-width: 0;'):
#                                 crack_chart = CrackGrowthChart()
#                                 state.components['crack_growth_chart'] = crack_chart
#                                 chart_manager.register_chart('crack_growth', crack_chart)
                            
#                             # Geometry Visualization (40%)
#                             with ui.card().classes('h-full').style('flex: 2; min-width: 0;'):
#                                 geom_viz = GeometryVisualization()
#                                 state.components['geometry_viz'] = geom_viz
#                                 chart_manager.register_chart('geometry', geom_viz)
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full'):
#                         fad_chart = FADChart()
#                         state.components['fad_chart'] = fad_chart
#                         chart_manager.register_chart('fad', fad_chart)
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full'):
#                         dk_chart = DeltaKChart()
#                         state.components['delta_k_chart'] = dk_chart
#                         chart_manager.register_chart('delta_k', dk_chart)
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full'):
#                         hist_chart = HistogramChart()
#                         state.components['histogram_chart'] = hist_chart
#                         chart_manager.register_chart('histogram', hist_chart)

#             # Right panel - Results summary
#             # Added shrink-0 to prevent being pushed off screen
#             with ui.scroll_area().classes('w-72 shrink-0 h-full border-l'):
#                 with ui.column().classes('w-full p-2'):
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # =======================================================================
#     # DELAYED INITIALIZATION (after UI is fully built)
#     # =======================================================================
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False  # Now allow events
        
#         if state.histogram_path:
#             handlers._load_histogram()
        
#         # Update result charts if we have existing results
#         if state.has_result:
#             def _update_all_charts():
#                 chart_manager.update_all(immediate=True)
#                 summary = state.components.get('summary_card')
#                 if summary:
#                     summary.refresh()
#             ui.timer(0.3, _update_all_charts, once=True)
    
#     ui.timer(0.2, _init_complete, once=True)



# # app/screens/fatigue/single/screen.py
# """Single fatigue analysis screen."""

# import logging
# from typing import TYPE_CHECKING, Optional
# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueSingleState
# from .handlers import FatigueSingleHandlers
# from .components import (
#     FatigueToolbar,
#     GeometryPanel,
#     MaterialPanel,
#     EnvironmentPanel,
#     SCFPanel,
#     CrackPanel,
#     ControlPanel,
#     SummaryCard,
#     CrackGrowthChart,
#     FADChart,
#     DeltaKChart,
#     HistogramChart,
#     HistogramSelector,
#     GeometryVisualization,
#     CalculationPipelineFlowchart
# )
# from .components.results.chart_manager import ChartManager
# from .components.results.calculation_pipeline import CalculationPipelineFlowchart

# logger = logging.getLogger(__name__)


# def fatigue_single_screen(ctx: 'AppContext', session_id: str):
#     """
#     Build the single fatigue analysis screen.
    
#     Args:
#         ctx: Application context
#         session_id: Session ID (REQUIRED - selector handles creation)
#     """
    
#     # Initialize state
#     state = FatigueSingleState()
    
#     # Load session with its latest analysis using service API
#     service = ctx.fatigue_service
#     session_with_analysis = service.get_session_with_analysis(session_id)
    
#     if session_with_analysis is None or session_with_analysis.session is None:
#         ui.label('ERROR: Session not found').classes('text-red text-xl')
#         ui.label(f'session_id: {session_id}')
#         return
    
#     # Hydrate state from session data
#     state.hydrate(session_with_analysis)
#     logger.info(f"Loaded session {session_id}, needs_recalc={session_with_analysis.needs_recalc}")
    
#     # Initialize handlers
#     handlers = FatigueSingleHandlers(ctx, state)
#     handlers._ui_updating = True  # Prevent events during UI build
    
#     # Create chart manager (before building UI)
#     chart_manager = ChartManager(state)
#     state.components['chart_manager'] = chart_manager
    
#     # ===========================================================================
#     # RESPONSIVE STYLES FOR COLLAPSIBLE PANELS
#     # ===========================================================================
    
#     ui.add_head_html('''
#     <style>
#         /* Responsive panel widths */
#         :root {
#             --left-panel-width: 320px;
#             --right-panel-width: 288px;
#         }
        
#         @media (max-width: 1400px) {
#             :root {
#                 --left-panel-width: 280px;
#                 --right-panel-width: 260px;
#             }
#         }
        
#         @media (min-width: 1801px) {
#             :root {
#                 --left-panel-width: 360px;
#                 --right-panel-width: 320px;
#             }
#         }
        
#         @media (max-width: 1200px) {
#             :root {
#                 --left-panel-width: 260px;
#                 --right-panel-width: 240px;
#             }
#         }
        
#         /* Panel base styles */
#         .panel-left {
#             width: var(--left-panel-width);
#             flex-shrink: 0;
#             transition: width 0.3s ease, margin 0.3s ease;
#         }
        
#         .panel-right {
#             width: var(--right-panel-width);
#             flex-shrink: 0;
#             transition: width 0.3s ease, margin 0.3s ease;
#         }
        
#         /* Collapsed states */
#         .panel-left.collapsed {
#             width: 0 !important;
#             overflow: hidden;
#             border: none !important;
#         }
        
#         .panel-right.collapsed {
#             width: 0 !important;
#             overflow: hidden;
#             border: none !important;
#         }
        
#         /* Toggle buttons - fixed position */
#         .panel-toggle {
#             position: fixed;
#             top: 50%;
#             transform: translateY(-50%);
#             z-index: 1000;
#             width: 24px;
#             height: 64px;
#             background: white;
#             border: 1px solid #e2e8f0;
#             cursor: pointer;
#             display: flex;
#             align-items: center;
#             justify-content: center;
#             font-size: 12px;
#             color: #64748b;
#             transition: all 0.3s ease;
#             box-shadow: 0 2px 4px rgba(0,0,0,0.1);
#         }
        
#         .panel-toggle:hover {
#             background: #f1f5f9;
#             color: #334155;
#         }
        
#         .panel-toggle-left {
#             left: calc(var(--left-panel-width) + 16px);
#             border-radius: 0 6px 6px 0;
#             border-left: none;
#         }
        
#         .panel-toggle-left.collapsed {
#             left: 16px;
#         }
        
#         .panel-toggle-right {
#             right: calc(var(--right-panel-width) + 16px);
#             border-radius: 6px 0 0 6px;
#             border-right: none;
#         }
        
#         .panel-toggle-right.collapsed {
#             right: 16px;
#         }
#     </style>
#     ''')
    
#     # ===========================================================================
#     # REFS FOR TOGGLE FUNCTIONALITY
#     # ===========================================================================
    
#     left_panel_ref = None
#     right_panel_ref = None
#     left_toggle_ref = None
#     right_toggle_ref = None
#     viz_tabs_ref = None
#     crack_tab_ref = None
#     panel_states = {'left': True, 'right': True}
    
#     # ===========================================================================
#     # MAIN LAYOUT
#     # ===========================================================================
    
#     # Main layout with padding
#     with ui.column().classes('w-full h-screen p-4 gap-2'):
#         # Toolbar
#         toolbar = FatigueToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content area
#         with ui.row().classes('w-full flex-grow gap-0 rounded-lg border').style('overflow: hidden'):
            
#             # ===================================================================
#             # LEFT PANEL - Inputs (scrollable)
#             # ===================================================================
#             with ui.scroll_area().classes('panel-left h-full border-r bg-gray-50') as left_panel:
#                 left_panel_ref = left_panel
#                 with ui.column().classes('w-full p-3 gap-2'):
                    
#                     ui.label('INPUT PARAMETERS').classes('text-xs font-bold text-gray-500 tracking-wider')
                    
#                     # # Histogram folder selector
#                     # histogram_selector = HistogramSelector(
#                     #     histogram_loader=ctx.fatigue_service._histogram_loader,
#                     #     initial_path=state.session.histogram_dataset_id if state.session else None,
#                     #     on_path_change=handlers.on_histogram_path_change,
#                     #     on_validation=handlers.on_histogram_validation
#                     # )
#                     # state.components['histogram_selector'] = histogram_selector
                    
#                     # # Water depth selector
#                     # with ui.card().classes('w-full'):
#                     #     ui.label('Water Depth').classes('font-medium text-sm')
                        
#                     #     initial_depths = [1000, 3000, 5000, 7000]
#                     #     if state.session and state.session.histogram_dataset_id:
#                     #         from pathlib import Path
#                     #         available = ctx.fatigue_service._histogram_loader.get_available_depths(
#                     #             Path(state.session.histogram_dataset_id)
#                     #         )
#                     #         if available:
#                     #             initial_depths = available
                        
#                     #     depth_select = ui.select(
#                     #         options=initial_depths,
#                     #         value=int(state.session.water_depth_ft) if state.session else 5000,
#                     #         on_change=lambda e: handlers.on_depth_change(e.value)
#                     #     ).classes('w-full').props('dense outlined')
#                     #     state.components['depth_select'] = depth_select

#                     histogram_selector = HistogramSelector(
#                         histogram_loader=ctx.fatigue_service._histogram_loader,
#                         initial_path=state.session.histogram_dataset_id if state.session else None,
#                         initial_depth=int(state.session.water_depth_ft) if state.session else 5000,
#                         expanded=state.expanded_panels.get('histogram', True),
#                         on_path_change=handlers.on_histogram_path_change,
#                         on_depth_change=handlers.on_depth_change,
#                         on_validation=handlers.on_histogram_validation,
#                         on_toggle=lambda e: handlers.on_panel_expand('histogram', e)
#                     )
#                     state.components['histogram_selector'] = histogram_selector
#                     state.components['depth_select'] = histogram_selector.depth_select

                    
#                     # Input panels
#                     state.components['geometry_panel'] = GeometryPanel(state, handlers)
#                     state.components['crack_panel'] = CrackPanel(state, handlers)
#                     state.components['environment_panel'] = EnvironmentPanel(state, handlers)
#                     state.components['material_panel'] = MaterialPanel(state, handlers)
#                     state.components['scf_panel'] = SCFPanel(state, handlers)
#                     state.components['control_panel'] = ControlPanel(state, handlers)
            
#             # ===================================================================
#             # CENTER PANEL - Visualizations
#             # ===================================================================
#             with ui.column().classes('h-full').style('flex: 1 1 0; min-width: 0; overflow: hidden'):
#                 with ui.tabs().classes('w-full') as viz_tabs:
#                     viz_tabs_ref = viz_tabs
#                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
#                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
#                     crack_tab_ref = crack_tab
#                     fad_tab = ui.tab('FAD', icon='radar')
#                     dk_tab = ui.tab('ΔK', icon='trending_up')
#                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                
#                 # Start with pipeline_tab for panzoom to initialize, then switch to crack_tab
#                 with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow overflow-hidden').props('keep-alive'):
#                     # Pipeline tab - full height
#                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
#                         pipeline = CalculationPipelineFlowchart(state)
#                         state.components['pipeline'] = pipeline
                    
#                     # Crack Growth tab - side by side with geometry
#                     with ui.tab_panel(crack_tab).classes('p-2 h-full overflow-hidden'):
#                         with ui.row().classes('w-full gap-2').style('height: 60%'):
#                             # Crack Growth Chart (left, 60%)
#                             with ui.card().classes('h-full').style('flex: 3; min-width: 0; overflow: hidden'):
#                                 crack_chart = CrackGrowthChart()
#                                 state.components['crack_growth_chart'] = crack_chart
#                                 chart_manager.register_chart('crack_growth', crack_chart)
                            
#                             # Geometry Visualization (right, 40%)
#                             with ui.card().classes('h-full').style('flex: 2; min-width: 0; overflow: hidden'):
#                                 geom_viz = GeometryVisualization()
#                                 state.components['geometry_viz'] = geom_viz
#                                 chart_manager.register_chart('geometry', geom_viz)
                    
#                     with ui.tab_panel(fad_tab).classes('p-2 h-full overflow-hidden'):
#                         fad_chart = FADChart()
#                         state.components['fad_chart'] = fad_chart
#                         chart_manager.register_chart('fad', fad_chart)
                    
#                     with ui.tab_panel(dk_tab).classes('p-2 h-full overflow-hidden'):
#                         dk_chart = DeltaKChart()
#                         state.components['delta_k_chart'] = dk_chart
#                         chart_manager.register_chart('delta_k', dk_chart)
                    
#                     with ui.tab_panel(hist_tab).classes('p-2 h-full overflow-hidden'):
#                         hist_chart = HistogramChart()
#                         state.components['histogram_chart'] = hist_chart
#                         chart_manager.register_chart('histogram', hist_chart)

#             # ===================================================================
#             # RIGHT PANEL - Results summary
#             # ===================================================================
#             with ui.scroll_area().classes('panel-right h-full border-l bg-gray-50') as right_panel:
#                 right_panel_ref = right_panel
#                 with ui.column().classes('w-full p-3'):
#                     ui.label('RESULTS').classes('text-xs font-bold text-gray-500 tracking-wider mb-2')
#                     state.components['summary_card'] = SummaryCard(state)
    
#     # ===========================================================================
#     # TOGGLE BUTTONS (fixed position, outside main layout)
#     # ===========================================================================
    
#     with ui.element('div').classes('panel-toggle panel-toggle-left') as left_toggle:
#         left_toggle_ref = left_toggle
#         ui.html('◀')
#         left_toggle.on('click', lambda: toggle_left())
    
#     with ui.element('div').classes('panel-toggle panel-toggle-right') as right_toggle:
#         right_toggle_ref = right_toggle
#         ui.html('▶')
#         right_toggle.on('click', lambda: toggle_right())
    
#     # ===========================================================================
#     # TOGGLE FUNCTIONS
#     # ===========================================================================
    
#     def toggle_left():
#         nonlocal panel_states
#         panel_states['left'] = not panel_states['left']
        
#         if panel_states['left']:
#             left_panel_ref.classes(remove='collapsed')
#             left_toggle_ref.classes(remove='collapsed')
#             ui.run_javascript("document.querySelector('.panel-toggle-left').innerHTML = '◀'")
#         else:
#             left_panel_ref.classes(add='collapsed')
#             left_toggle_ref.classes(add='collapsed')
#             ui.run_javascript("document.querySelector('.panel-toggle-left').innerHTML = '▶'")
    
#     def toggle_right():
#         nonlocal panel_states
#         panel_states['right'] = not panel_states['right']
        
#         if panel_states['right']:
#             right_panel_ref.classes(remove='collapsed')
#             right_toggle_ref.classes(remove='collapsed')
#             ui.run_javascript("document.querySelector('.panel-toggle-right').innerHTML = '▶'")
#         else:
#             right_panel_ref.classes(add='collapsed')
#             right_toggle_ref.classes(add='collapsed')
#             ui.run_javascript("document.querySelector('.panel-toggle-right').innerHTML = '◀'")
    
#     # ===========================================================================
#     # DELAYED INITIALIZATION
#     # ===========================================================================
    
#     def _init_complete():
#         """Initialize UI state after build is complete."""
#         handlers._update_ui_for_selections()
#         handlers._ui_updating = False
        
#         if state.histogram_path:
#             handlers._load_histogram()
        
#         if state.has_result:
#             def _update_all_charts():
#                 chart_manager.update_all(immediate=True)
#                 summary = state.components.get('summary_card')
#                 if summary:
#                     summary.refresh()
#             ui.timer(0.3, _update_all_charts, once=True)
        
#         # Switch to Crack Growth tab after panzoom initializes
#         def _switch_to_crack_tab():
#             viz_tabs_ref.set_value(crack_tab_ref)
#         ui.timer(0.5, _switch_to_crack_tab, once=True)
    
#     ui.timer(0.2, _init_complete, once=True)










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
    
    # ===========================================================================
    # RESPONSIVE STYLES FOR COLLAPSIBLE PANELS
    # ===========================================================================
    
    # ui.add_head_html('''
    # <style>
    #     /* Responsive panel widths */
    #     :root {
    #         --left-panel-width: 320px;
    #         --right-panel-width: 288px;
    #     }
        
    #     @media (max-width: 1400px) {
    #         :root {
    #             --left-panel-width: 280px;
    #             --right-panel-width: 260px;
    #         }
    #     }
        
    #     @media (min-width: 1801px) {
    #         :root {
    #             --left-panel-width: 360px;
    #             --right-panel-width: 320px;
    #         }
    #     }
        
    #     @media (max-width: 1200px) {
    #         :root {
    #             --left-panel-width: 260px;
    #             --right-panel-width: 240px;
    #         }
    #     }
        
    #     /* Panel base styles */
    #     .panel-left {
    #         width: var(--left-panel-width);
    #         flex-shrink: 0;
    #         transition: width 0.3s ease, margin 0.3s ease;
    #     }
        
    #     .panel-right {
    #         width: var(--right-panel-width);
    #         flex-shrink: 0;
    #         transition: width 0.3s ease, margin 0.3s ease;
    #     }
        
    #     /* Collapsed states */
    #     .panel-left.collapsed {
    #         width: 0 !important;
    #         overflow: hidden;
    #         border: none !important;
    #         padding: 0 !important;
    #         margin: 0 !important;
    #     }
        
    #     .panel-right.collapsed {
    #         width: 0 !important;
    #         overflow: hidden;
    #         border: none !important;
    #         padding: 0 !important;
    #         margin: 0 !important;
    #     }
        
    #     /* Toggle buttons - fixed position */
    #     .panel-toggle {
    #         position: fixed;
    #         top: 50%;
    #         transform: translateY(-50%);
    #         z-index: 1000;
    #         width: 24px;
    #         height: 64px;
    #         background: white;
    #         border: 1px solid #e2e8f0;
    #         cursor: pointer;
    #         display: flex;
    #         align-items: center;
    #         justify-content: center;
    #         font-size: 12px;
    #         color: #64748b;
    #         transition: all 0.3s ease;
    #         box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    #     }
        
    #     .panel-toggle:hover {
    #         background: #f1f5f9;
    #         color: #334155;
    #     }
        
    #     .panel-toggle-left {
    #         left: calc(var(--left-panel-width) + 16px);
    #         border-radius: 0 6px 6px 0;
    #         border-left: none;
    #     }
        
    #     .panel-toggle-left.collapsed {
    #         left: 16px;
    #     }
        
    #     .panel-toggle-right {
    #         right: calc(var(--right-panel-width) + 16px);
    #         border-radius: 6px 0 0 6px;
    #         border-right: none;
    #     }
        
    #     .panel-toggle-right.collapsed {
    #         right: 16px;
    #     }
                     
    #     .thin-scrollbar {
    #         scrollbar-width: thin; /* Firefox */
    #         scrollbar-color: #d1d5db transparent; /* Firefox: thumb track */
    #     }
        
    #     .thin-scrollbar::-webkit-scrollbar {
    #         width: 6px;
    #     }
        
    #     .thin-scrollbar::-webkit-scrollbar-track {
    #         background: transparent;
    #     }
        
    #     .thin-scrollbar::-webkit-scrollbar-thumb {
    #         background-color: #d1d5db;
    #         border-radius: 3px;
    #     }
        
    #     .thin-scrollbar::-webkit-scrollbar-thumb:hover {
    #         background-color: #9ca3af;
    #     }

    #     /* ===============================================================
    #     RESPONSIVE SCREEN PADDING
    #     =============================================================== */
        
    #     .main-container {
    #         padding: 16px;  /* Default / small screens */
    #         max-height: 100vh;
    #         overflow: hidden;
    #         box-sizing: border-box;
    #     }
        
    #     /* 1920x1080 screens (1800px+ width) */
    #     @media (min-width: 1800px) {
    #         .main-container {
    #             padding: 20px 32px;  /* top/bottom: 20px, left/right: 32px */
    #         }
    #     }
        
    #     /* 2560x1440 screens (2400px+ width) */
    #     @media (min-width: 2400px) {
    #         .main-container {
    #             padding: 24px 48px;  /* top/bottom: 24px, left/right: 48px */
    #         }
    #     }
        
    #     /* Extra large screens (3000px+) */
    #     @media (min-width: 3000px) {
    #         .main-container {
    #             padding: 32px 64px;
    #         }
    #     }
        
    #     /* Smaller screens (laptops, etc) */
    #     @media (max-width: 1400px) {
    #         .main-container {
    #             padding: 12px 16px;
    #         }
    #     }

    # </style>
    # ''')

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
    
    # # ===========================================================================
    # # MAIN LAYOUT
    # # ===========================================================================
    
    # # Main layout with padding
    # with ui.column().classes('w-full h-screen p-4 gap-2'):
    #     # Toolbar
    #     toolbar = FatigueToolbar(state, handlers)
    #     state.components['toolbar'] = toolbar
        
    #     # Main content area
    #     with ui.row().classes('w-full flex-grow gap-0 rounded-lg border').style('overflow: hidden'):
            
    #         # ===================================================================
    #         # LEFT PANEL - Inputs (scrollable)
    #         # ===================================================================
    #         with ui.scroll_area().classes('panel-left h-full border-r bg-white thin-scrollbar') as left_panel:
    #             left_panel_ref = left_panel
    #             with ui.column().classes('w-full p-3 gap-3'):
                    
    #                 # Histogram + Water Depth
    #                 histogram_selector = HistogramSelector(
    #                     histogram_loader=ctx.fatigue_service._histogram_loader,
    #                     initial_path=state.session.histogram_dataset_id if state.session else None,
    #                     initial_depth=int(state.session.water_depth_ft) if state.session else 5000,
    #                     expanded=state.expanded_panels.get('histogram', True),
    #                     on_path_change=handlers.on_histogram_path_change,
    #                     on_depth_change=handlers.on_depth_change,
    #                     on_validation=handlers.on_histogram_validation,
    #                     on_toggle=lambda e: handlers.on_panel_expand('histogram', e)
    #                 )
    #                 state.components['histogram_selector'] = histogram_selector
    #                 state.components['depth_select'] = histogram_selector.depth_select
                    
    #                 # Input panels
    #                 state.components['geometry_panel'] = GeometryPanel(state, handlers)
    #                 state.components['crack_panel'] = CrackPanel(state, handlers)
    #                 state.components['environment_panel'] = EnvironmentPanel(state, handlers)
    #                 state.components['material_panel'] = MaterialPanel(state, handlers)
    #                 state.components['scf_panel'] = SCFPanel(state, handlers)
    #                 state.components['control_panel'] = ControlPanel(state, handlers)
            
    #         # ===================================================================
    #         # CENTER PANEL - Visualizations
    #         # ===================================================================
    #         with ui.column().classes('h-full').style('flex: 1 1 0; min-width: 0; overflow: hidden'):
    #             with ui.tabs().classes('w-full') as viz_tabs:
    #                 viz_tabs_ref = viz_tabs
    #                 pipeline_tab = ui.tab('Pipeline', icon='account_tree')
    #                 crack_tab = ui.tab('Crack Growth', icon='show_chart')
    #                 crack_tab_ref = crack_tab
    #                 fad_tab = ui.tab('FAD', icon='radar')
    #                 dk_tab = ui.tab('ΔK', icon='trending_up')
    #                 hist_tab = ui.tab('Histogram', icon='bar_chart')
                
    #             # Start with pipeline_tab for panzoom to initialize, then switch to crack_tab
    #             with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow overflow-hidden').props('keep-alive'):
    #                 # Pipeline tab - full height
    #                 with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
    #                     pipeline = CalculationPipelineFlowchart(state)
    #                     state.components['pipeline'] = pipeline
                    
    #                 # Crack Growth tab - side by side with geometry
    #                 with ui.tab_panel(crack_tab).classes('p-2 h-full overflow-hidden'):
    #                     with ui.row().classes('w-full gap-2').style('height: 60%'):
    #                         # Crack Growth Chart (left, 60%)
    #                         with ui.card().classes('h-full').style('flex: 3; min-width: 0; overflow: hidden'):
    #                             crack_chart = CrackGrowthChart()
    #                             state.components['crack_growth_chart'] = crack_chart
    #                             chart_manager.register_chart('crack_growth', crack_chart)
                            
    #                         # Geometry Visualization (right, 40%)
    #                         with ui.card().classes('h-full').style('flex: 2; min-width: 0; overflow: hidden'):
    #                             geom_viz = GeometryVisualization()
    #                             state.components['geometry_viz'] = geom_viz
    #                             chart_manager.register_chart('geometry', geom_viz)
                    
    #                 with ui.tab_panel(fad_tab).classes('p-2 h-full overflow-hidden'):
    #                     fad_chart = FADChart()
    #                     state.components['fad_chart'] = fad_chart
    #                     chart_manager.register_chart('fad', fad_chart)
                    
    #                 with ui.tab_panel(dk_tab).classes('p-2 h-full overflow-hidden'):
    #                     dk_chart = DeltaKChart()
    #                     state.components['delta_k_chart'] = dk_chart
    #                     chart_manager.register_chart('delta_k', dk_chart)
                    
    #                 with ui.tab_panel(hist_tab).classes('p-2 h-full overflow-hidden'):
    #                     hist_chart = HistogramChart()
    #                     state.components['histogram_chart'] = hist_chart
    #                     chart_manager.register_chart('histogram', hist_chart)

    #         # ===================================================================
    #         # RIGHT PANEL - Results summary
    #         # ===================================================================
    #         with ui.scroll_area().classes('panel-right h-full border-l bg-gray-50') as right_panel:
    #             right_panel_ref = right_panel
    #             with ui.column().classes('w-full p-3'):
    #                 ui.label('RESULTS').classes('text-xs font-bold text-gray-500 tracking-wider mb-2')
    #                 state.components['summary_card'] = SummaryCard(state)


    # ===========================================================================
    # MAIN LAYOUT
    # ===========================================================================

    # # Main layout with padding
    # with ui.column().classes('w-full h-screen p-4 gap-3 bg-gray-50'):
    #     # Toolbar
    #     toolbar = FatigueToolbar(state, handlers)
    #     state.components['toolbar'] = toolbar
        
    #     # Main content area - no outer border, just gap between panels
    #     with ui.row().classes('w-full flex-grow gap-3').style('overflow: hidden; min-height: 0;'):
            
    #         # ===================================================================
    #         # LEFT PANEL - Input cards (no parent card, just scrollable area)
    #         # ===================================================================
    #         with ui.scroll_area().classes('panel-left h-full thin-scrollbar').style('background: transparent;') as left_panel:
    #             left_panel_ref = left_panel
    #             with ui.column().classes('w-full gap-3 pr-1'):
                    
    #                 # Histogram + Water Depth
    #                 histogram_selector = HistogramSelector(
    #                     histogram_loader=ctx.fatigue_service._histogram_loader,
    #                     initial_path=state.session.histogram_dataset_id if state.session else None,
    #                     initial_depth=int(state.session.water_depth_ft) if state.session else 5000,
    #                     expanded=state.expanded_panels.get('histogram', True),
    #                     on_path_change=handlers.on_histogram_path_change,
    #                     on_depth_change=handlers.on_depth_change,
    #                     on_validation=handlers.on_histogram_validation,
    #                     on_toggle=lambda e: handlers.on_panel_expand('histogram', e)
    #                 )
    #                 state.components['histogram_selector'] = histogram_selector
    #                 state.components['depth_select'] = histogram_selector.depth_select
                    
    #                 # Input panels
    #                 state.components['geometry_panel'] = GeometryPanel(state, handlers)
    #                 state.components['crack_panel'] = CrackPanel(state, handlers)
    #                 state.components['environment_panel'] = EnvironmentPanel(state, handlers)
    #                 state.components['material_panel'] = MaterialPanel(state, handlers)
    #                 state.components['scf_panel'] = SCFPanel(state, handlers)
    #                 state.components['control_panel'] = ControlPanel(state, handlers)
            
    #         # ===================================================================
    #         # CENTER PANEL - Visualizations (card with rounded corners)
    #         # ===================================================================
    #         with ui.card().classes('h-full bg-white rounded-lg border border-gray-200').props('flat').style('flex: 1 1 0; min-width: 0; overflow: hidden;'):
    #             with ui.column().classes('w-full h-full'):
    #                 with ui.tabs().classes('w-full') as viz_tabs:
    #                     viz_tabs_ref = viz_tabs
    #                     pipeline_tab = ui.tab('Pipeline', icon='account_tree')
    #                     crack_tab = ui.tab('Crack Growth', icon='show_chart')
    #                     crack_tab_ref = crack_tab
    #                     fad_tab = ui.tab('FAD', icon='radar')
    #                     dk_tab = ui.tab('ΔK', icon='trending_up')
    #                     hist_tab = ui.tab('Histogram', icon='bar_chart')
                    
    #                 with ui.tab_panels(viz_tabs, value=pipeline_tab).classes('w-full flex-grow overflow-hidden').props('keep-alive'):
    #                     # Pipeline tab
    #                     with ui.tab_panel(pipeline_tab).classes('p-0 h-full'):
    #                         pipeline = CalculationPipelineFlowchart(state)
    #                         state.components['pipeline'] = pipeline
                        
    #                     # Crack Growth tab
    #                     with ui.tab_panel(crack_tab).classes('p-2 h-full overflow-hidden'):
    #                         with ui.row().classes('w-full gap-2').style('height: 60%'):
    #                             with ui.card().classes('h-full').style('flex: 3; min-width: 0; overflow: hidden'):
    #                                 crack_chart = CrackGrowthChart()
    #                                 state.components['crack_growth_chart'] = crack_chart
    #                                 chart_manager.register_chart('crack_growth', crack_chart)
                                
    #                             with ui.card().classes('h-full').style('flex: 2; min-width: 0; overflow: hidden'):
    #                                 geom_viz = GeometryVisualization()
    #                                 state.components['geometry_viz'] = geom_viz
    #                                 chart_manager.register_chart('geometry', geom_viz)
                        
    #                     with ui.tab_panel(fad_tab).classes('p-2 h-full overflow-hidden'):
    #                         fad_chart = FADChart()
    #                         state.components['fad_chart'] = fad_chart
    #                         chart_manager.register_chart('fad', fad_chart)
                        
    #                     with ui.tab_panel(dk_tab).classes('p-2 h-full overflow-hidden'):
    #                         dk_chart = DeltaKChart()
    #                         state.components['delta_k_chart'] = dk_chart
    #                         chart_manager.register_chart('delta_k', dk_chart)
                        
    #                     with ui.tab_panel(hist_tab).classes('p-2 h-full overflow-hidden'):
    #                         hist_chart = HistogramChart()
    #                         state.components['histogram_chart'] = hist_chart
    #                         chart_manager.register_chart('histogram', hist_chart)

    #         # ===================================================================
    #         # RIGHT PANEL - Results summary (no parent card, just scrollable)
    #         # ===================================================================
    #         with ui.scroll_area().classes('panel-right h-full thin-scrollbar').style('background: transparent;') as right_panel:
    #             right_panel_ref = right_panel
    #             with ui.column().classes('w-full gap-3 pl-1'):
    #                 state.components['summary_card'] = SummaryCard(state)

    # ===========================================================================
    # MAIN LAYOUT
    # ===========================================================================

    # Main layout with padding
    with ui.column().classes('w-full gap-3 bg-white main-container'):
        # Toolbar
        toolbar = FatigueToolbar(state, handlers)
        state.components['toolbar'] = toolbar
        
        # Main content area
        # with ui.row().classes('w-full flex-grow gap-6').style('overflow: hidden; min-height: 0;'):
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
                        
                        # # Crack Growth tab
                        # with ui.tab_panel(crack_tab).classes('p-2 h-full overflow-hidden'):
                        #     with ui.row().classes('w-full gap-2').style('height: 60%'):
                        #         with ui.card().classes('h-full').style('flex: 3; min-width: 0; overflow: hidden'):
                        #             crack_chart = CrackGrowthChart()
                        #             state.components['crack_growth_chart'] = crack_chart
                        #             chart_manager.register_chart('crack_growth', crack_chart)
                                
                        #         with ui.card().classes('h-full').style('flex: 2; min-width: 0; overflow: hidden'):
                        #             geom_viz = GeometryVisualization()
                        #             state.components['geometry_viz'] = geom_viz
                        #             chart_manager.register_chart('geometry', geom_viz)

                        # with ui.tab_panel(crack_tab).classes('p-0 h-full overflow-hidden'):
                        # with ui.tab_panel(crack_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                        #     with ui.row().classes('w-full h-full').style('height: 60%'):
                        #         # Chart section (60%)
                        #         with ui.element('div').classes('h-full').style('flex: 3; min-width: 0; overflow: hidden; padding: 12px;'):
                        #             crack_chart = CrackGrowthChart()
                        #             state.components['crack_growth_chart'] = crack_chart
                        #             chart_manager.register_chart('crack_growth', crack_chart)
                                
                        #         # Vertical divider
                        #         ui.element('div').classes('h-full w-px bg-gray-200')
                                
                        #         # Geometry section (40%)
                        #         with ui.element('div').classes('h-full').style('flex: 2; min-width: 0; overflow: hidden; padding: 12px;'):
                        #             geom_viz = GeometryVisualization()
                        #             state.components['geometry_viz'] = geom_viz
                        #             chart_manager.register_chart('geometry', geom_viz)

                        # Crack Growth tab - stacked vertically
                        # with ui.tab_panel(crack_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                        #     with ui.column().classes('w-full h-full gap-2'):
                        #         # Chart takes 65% height
                        #         with ui.element('div').classes('w-full').style('height: 55%; min-height: 0;'):
                        #             crack_chart = CrackGrowthChart()
                        #             state.components['crack_growth_chart'] = crack_chart
                        #             chart_manager.register_chart('crack_growth', crack_chart)
                                
                        #         # Geometry takes 35% height
                        #         with ui.element('div').classes('w-full').style('height: 45%; min-height: 0;'):
                        #             geom_viz = GeometryVisualization()
                        #             state.components['geometry_viz'] = geom_viz
                        #             chart_manager.register_chart('geometry', geom_viz)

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
                        
                        # with ui.tab_panel(fad_tab).classes('p-2 h-full overflow-hidden'):
                        with ui.tab_panel(fad_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                            fad_chart = FADChart()
                            state.components['fad_chart'] = fad_chart
                            chart_manager.register_chart('fad', fad_chart)
                        
                        # with ui.tab_panel(dk_tab).classes('p-2 h-full overflow-hidden'):
                        with ui.tab_panel(dk_tab).classes('pt-4 px-2 pb-2 h-full overflow-hidden'):
                            dk_chart = DeltaKChart()
                            state.components['delta_k_chart'] = dk_chart
                            chart_manager.register_chart('delta_k', dk_chart)
                        
                        # with ui.tab_panel(hist_tab).classes('p-2 h-full overflow-hidden'):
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