"""
Skeleton loading components for the corrosion session manager.
"""

from nicegui import ui


def render_stats_skeleton(container) -> None:
    """Render skeleton loading state for stats panel."""
    container.clear()
    with container:
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-3'):
                # Header
                ui.element('div').classes('w-20 h-3 skeleton')
                
                # Total row
                with ui.row().classes('w-full justify-between items-center mt-2'):
                    ui.element('div').classes('w-12 h-4 skeleton')
                    ui.element('div').classes('w-8 h-4 skeleton')
                
                ui.separator().classes('my-2')
                
                # Stat rows
                for _ in range(4):
                    with ui.row().classes('w-full justify-between items-center'):
                        with ui.row().classes('items-center gap-2'):
                            ui.element('div').classes('w-2 h-2 rounded-full skeleton')
                            ui.element('div').classes('w-16 h-3 skeleton')
                        ui.element('div').classes('w-6 h-3 skeleton')
        
        ui.separator()
        
        # Recent activity skeleton
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-3'):
                ui.element('div').classes('w-24 h-3 skeleton')
                
                for _ in range(3):
                    with ui.row().classes('w-full items-center gap-2 p-2'):
                        ui.element('div').classes('w-5 h-5 rounded skeleton')
                        with ui.column().classes('flex-grow gap-1'):
                            ui.element('div').classes('w-full h-3 skeleton')
                            ui.element('div').classes('w-16 h-2 skeleton')


def render_list_skeleton(container) -> None:
    """Render skeleton loading state for list panel."""
    container.clear()
    with container:
        for _ in range(5):
            with ui.card().classes('w-full p-0').props('flat bordered'):
                with ui.row().classes('w-full items-center px-3 py-4 gap-3'):
                    # Status dot
                    ui.element('div').classes('w-1.5 h-5 rounded-full skeleton')
                    
                    # Icon
                    ui.element('div').classes('w-6 h-6 rounded skeleton')
                    
                    # Content
                    with ui.column().classes('flex-grow gap-2'):
                        ui.element('div').classes('w-3/4 h-4 skeleton')
                        ui.element('div').classes('w-1/2 h-3 skeleton')
                    
                    # Result
                    ui.element('div').classes('w-10 h-5 skeleton')
                    
                    # Arrow
                    ui.element('div').classes('w-6 h-6 rounded skeleton')


def render_preview_skeleton(container) -> None:
    """Render skeleton loading state for preview panel."""
    container.clear()
    with container:
        with ui.card().classes('w-full').props('flat bordered'):
            with ui.column().classes('w-full p-3 gap-4'):
                # Header label
                ui.element('div').classes('w-16 h-3 skeleton')
                
                # Title row
                with ui.row().classes('w-full items-start gap-3'):
                    ui.element('div').classes('w-10 h-10 rounded-lg skeleton')
                    with ui.column().classes('flex-grow gap-2'):
                        ui.element('div').classes('w-3/4 h-5 skeleton')
                        ui.element('div').classes('w-16 h-3 skeleton')
                
                # Status badge
                ui.element('div').classes('w-20 h-6 rounded-full skeleton')
                
                ui.separator()
                
                # Stats section
                with ui.column().classes('w-full gap-3'):
                    ui.element('div').classes('w-20 h-3 skeleton')
                    with ui.row().classes('items-baseline gap-2'):
                        ui.element('div').classes('w-16 h-8 skeleton')
                        ui.element('div').classes('w-12 h-4 skeleton')
                
                ui.separator()
                
                # Details
                for _ in range(3):
                    with ui.row().classes('w-full justify-between'):
                        ui.element('div').classes('w-16 h-3 skeleton')
                        ui.element('div').classes('w-24 h-3 skeleton')
        
        # Action buttons skeleton
        with ui.row().classes('w-full gap-2 mt-3'):
            ui.element('div').classes('flex-grow h-9 rounded skeleton')
            ui.element('div').classes('w-10 h-9 rounded skeleton')
            ui.element('div').classes('w-10 h-9 rounded skeleton')