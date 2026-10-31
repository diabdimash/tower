# # app/components/nav.py
# from typing import Optional
# from nicegui import ui

# def _go(route: str):
#     ui.run_javascript(f"""
#       (async () => {{
#         try {{ await window.UT?.PC?.flush?.(); }} catch(_) {{}}
#         window.location.assign('{route}');
#       }})();
#     """)

# def nav_header(active: str, dataset_id: Optional[str] = None):
#     with ui.header().classes('app-header items-center justify-between px-3'):
#         with ui.row().classes('items-center gap-3'):
#             ui.icon('tune').classes('text-white')
#             ui.label('Tower - UT Studio').classes('app-logo text-base font-semibold')

#             with ui.row().classes('gap-2'):
#                 def tab(label, route, key):
#                     cls = 'tab ' + ('tab-active ' if active == key else '')
#                     btn = ui.button(label).props('unelevated').classes(cls)
#                     btn.on('click', lambda _=None, r=route: _go(r))

#                 tab('Grid', '/', 'grid')
#                 tab('Calculations', '/calc', 'calc')
#                 tab('Reports', '/reports', 'reports')
#                 tab('Settings', '/settings', 'settings')

#         with ui.row().classes('items-center gap-3'):
#             if dataset_id:
#                 ui.label(f'Dataset: {dataset_id}').classes('text-xs text-white/80')
#             ui.button(icon='search', on_click=lambda: ui.run_javascript(
#                 "window.dispatchEvent(new KeyboardEvent('keydown',{key:'k',ctrlKey:true}))"
#             )).props('round flat dense').classes('text-white')


# app/components/nav.py
from typing import Optional
from nicegui import ui

def _go(route: str):
    ui.run_javascript(f"""
      (async () => {{
        try {{ await window.UT?.PC?.flush?.(); }} catch(_) {{}}
        window.location.assign('{route}');
      }})();
    """)

def nav_header(active: str, session_id: Optional[str] = None, session_name: Optional[str] = None, dataset_id: Optional[str] = None):
    """Navigation header that works with both session-based and legacy dataset-based navigation."""
    with ui.header().classes('app-header items-center justify-between px-3'):
        with ui.row().classes('items-center gap-3'):
            ui.icon('tune').classes('text-white')
            ui.label('Eng Suite').classes('app-logo text-base font-semibold')

            with ui.row().classes('gap-2'):
                def tab(label, route, key):
                    cls = 'tab ' + ('tab-active ' if active == key else '')
                    btn = ui.button(label).props('unelevated').classes(cls)
                    btn.on('click', lambda _=None, r=route: _go(r))

                # If we have a session_id, use session-based navigation
                if session_id:
                    tab('Grid', f'/corrosion/lml/session/{session_id}/grid', 'grid')
                    tab('Calculations', f'/corrosion/lml/session/{session_id}/calc', 'calc')
                    # Add other session-based tabs as needed
                else:
                    # Fallback to root navigation
                    tab('Sessions', '/corrosion/lml/sessions', 'sessions')
                    tab('Home', '/', 'home')

        with ui.row().classes('items-center gap-3'):
            # Display session info if available
            if session_name:
                ui.label(f'Session: {session_name}').classes('text-xs text-white/80')
            elif dataset_id:
                ui.label(f'Dataset: {dataset_id}').classes('text-xs text-white/80')
                
            ui.button(icon='search', on_click=lambda: ui.run_javascript(
                "window.dispatchEvent(new KeyboardEvent('keydown',{key:'k',ctrlKey:true}))"
            )).props('round flat dense').classes('text-white')