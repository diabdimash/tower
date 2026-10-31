# SCREENS = {}
# def screen(path: str):
#     def deco(fn):
#         SCREENS[path] = fn
#         return fn
#     return deco

#app/screens/_ini_.py
# app/screens/__init__.py
from typing import Dict, Callable, Optional
from nicegui import ui

# Keep existing screen registry
SCREENS: Dict[str, Callable] = {}

def screen(path: str):
    """Decorator to register screens."""
    def decorator(func):
        SCREENS[path] = func
        return func
    return decorator

def register_screens(app, ctx):
    """Register all screens with proper routing."""
    
    # Dashboard
    @ui.page('/')
    def dashboard():
        from .dashboard import dashboard_screen
        dashboard_screen(ctx)
    
    # Session selector
    # @ui.page('/corrosion/lml/sessions')
    # def sessions():
    #     from .session_selector import session_selector
    #     session_selector(ctx)

    # @ui.page('/corrosion/lml')
    # def corrosion_manager():
    #     from .corrosion.shared.corrosion_session_manager import corrosion_session_manager
    #     corrosion_session_manager(ctx, initial_tab='sessions')

    # @ui.page('/corrosion/lml')
    # def corrosion_manager():
    #     from .corrosion.session_manager.screen import corrosion_session_manager
    #     corrosion_session_manager(ctx, initial_tab='sessions')
    @ui.page('/corrosion/lml')
    def corrosion_manager(tab: str = 'sessions'):  # <- Add parameter with default
        from .corrosion.session_manager.screen import corrosion_session_manager
        corrosion_session_manager(ctx, initial_tab=tab)

    # Backwards compatibility - redirect to manager
    # @ui.page('/corrosion/lml/sessions')
    # def sessions_redirect():
    #     from .corrosion.shared.corrosion_session_manager import corrosion_session_manager
    #     corrosion_session_manager(ctx, initial_tab='sessions')
    
    # Session-based Grid screen
    @ui.page('/corrosion/lml/session/{session_id}/grid')
    def grid_session(session_id: str):
        from .grid_screen import grid_screen
        grid_screen(ctx, session_id)
    
    # Session-based Calc screen
    @ui.page('/corrosion/lml/session/{session_id}/calc')
    def calc_session(session_id: str):
        from .calc_screen import calc_screen
        calc_screen(ctx, session_id)
    
    # Batch routes
    @ui.page('/corrosion/lml/batch')
    def batch_route_new():
        from .batch_screen import batch_screen
        batch_screen(ctx, batch_id=None)

    @ui.page('/corrosion/lml/batch/{batch_id}')
    def batch_route_existing(batch_id: str):
        from .batch_screen import batch_screen
        batch_screen(ctx, batch_id=batch_id)


    @ui.page('/fatigue')
    # def fatigue_single():
    #     from .fatigue.shared.fatigue_session_selector import fatigue_session_selector
    #     fatigue_session_selector(ctx, mode='single')
    def fatigue_main():
        from .fatigue.session_manager.screen import fatigue_session_manager
        fatigue_session_manager(ctx)

    
    @ui.page('/fatigue/session/{session_id}')
    def fatigue_session(session_id: str):
        from .fatigue.single.screen import fatigue_single_screen
        fatigue_single_screen(ctx, session_id)

    # @ui.page('/fatigue/batch')
    # def fatigue_batch():
    #     from .fatigue.shared.fatigue_session_selector import fatigue_session_selector
    #     fatigue_session_selector(ctx, mode='batch')
    # Batch view - Session Manager with batch filter
    @ui.page('/fatigue/batch')
    def fatigue_batch_main():
        from .fatigue.session_manager.screen import fatigue_session_manager
        fatigue_session_manager(ctx, initial_tab='batches')

    @ui.page('/fatigue/batch/{batch_id}')
    def fatigue_batch_session(batch_id: str):
        from .fatigue.batch.screen import fatigue_batch_screen
        fatigue_batch_screen(ctx, batch_id)

    # @ui.page('/fatigue/session/{session_id}/joint/{joint_id}')
    # def fatigue_session_joint(session_id: str, joint_id: str):
    #     from .fatigue.single.screen import fatigue_single_screen
    #     fatigue_single_screen(ctx, session_id, joint_id)
        
# Import screens to ensure they're registered with the @screen decorator
from . import dashboard

from . import grid_screen
from . import calc_screen
from . import batch_screen  # Uncomment if you have batch functionality


