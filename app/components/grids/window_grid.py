#window_grid.py
from typing import Optional, List
from nicegui import ui
from app.models.bands import Band, DEFAULT_BANDS


def get_color_for_thickness(value: float, bands: List[Band] = DEFAULT_BANDS) -> tuple[str, str]:
    """Return (background_color, text_color) for a thickness value."""
    for band in bands:
        if band.lo <= value < band.hi:
            bg = f"#{band.bg}"
            fg = f"#{band.fg}" if band.fg else "#000000"
            return bg, fg
    # Default gray for out of range
    return "#e5e7eb", "#000000"

# def create_grid_visualization(window_data: dict) -> ui.element:
#     """Create a grid visualization with toggle for showing values."""
    
#     # Get data
#     window_grid = window_data.get('window_grid', [])
#     circum_prof = window_data.get('circum_profile', [])
#     axial_prof = window_data.get('axial_profile', [])
    
#     if not window_grid:
#         ui.label('No grid data available').classes('text-gray-500')
#         return
    
#     with ui.column().classes('w-full gap-4'):
        
#         # Color legend at top
#         with ui.card().classes('w-full p-2'):
#             ui.label('Thickness Legend (mm)').classes('text-xs font-semibold mb-1')
#             with ui.row().classes('gap-1 flex-wrap justify-center'):
#                 for band in DEFAULT_BANDS:
#                     bg = f"#{band.bg}"
#                     fg = f"#{band.fg}" if band.fg else "#000000"
#                     ui.label(f'{band.lo:.0f}-{band.hi:.0f}').classes('px-2 py-1').style(
#                         f'background: {bg}; color: {fg}; font-size: 10px; border-radius: 3px;'
#                     )
        
#         # Toggle switch for showing values
#         with ui.row().classes('items-center gap-4 justify-center'):
#             show_switch = ui.switch('Show thickness values', value=False)
#             ui.label('').bind_text_from(show_switch, 'value', lambda v: f'(Values: {"ON" if v else "OFF"})')
        
#         # Grid container
#         grid_container = ui.column().classes('w-full flex justify-center')
        
#         def rebuild_grid():
#             """Clear and rebuild the entire grid."""
#             show_vals = show_switch.value
#             print(f"DEBUG: Rebuilding grid with show_values={show_vals}")
#             ui.notify(f'Grid mode: {"Values ON" if show_vals else "Values OFF"}', position='top')
            
#             # Clear container
#             grid_container.clear()
            
#             # Rebuild grid
#             with grid_container:
#                 with ui.element('div').classes('overflow-auto').style('max-height: 700px;'):
#                     with ui.element('table').classes('border-collapse mx-auto'):
                        
#                         # Header row
#                         with ui.element('tr'):
#                             ui.element('td').style('width: 60px; height: 40px;')
                            
#                             for j, val in enumerate(axial_prof):
#                                 if val is not None:
#                                     bg, fg = get_color_for_thickness(val)
#                                     cell_width = '35px' if show_vals else '20px'
#                                     with ui.element('td').style(
#                                         f'background: {bg}; color: {fg}; '
#                                         f'width: {cell_width}; height: 40px; '
#                                         f'text-align: center; vertical-align: middle; '
#                                         f'font-size: 10px; border: 1px solid #e5e7eb; '
#                                         f'writing-mode: vertical-rl; text-orientation: mixed;'
#                                     ):
#                                         ui.html(f'{val:.1f}')
                        
#                         # Data rows
#                         for i, row in enumerate(window_grid):
#                             with ui.element('tr'):
#                                 # Circum profile
#                                 if i < len(circum_prof) and circum_prof[i] is not None:
#                                     bg, fg = get_color_for_thickness(circum_prof[i])
#                                     cell_height = '35px' if show_vals else '20px'
#                                     with ui.element('td').style(
#                                         f'background: {bg}; color: {fg}; '
#                                         f'width: 60px; height: {cell_height}; '
#                                         f'text-align: center; vertical-align: middle; '
#                                         f'font-size: 10px; border: 1px solid #e5e7eb;'
#                                     ):
#                                         ui.html(f'{circum_prof[i]:.1f}')
#                                 else:
#                                     cell_height = '35px' if show_vals else '20px'
#                                     ui.element('td').style(f'width: 60px; height: {cell_height};')
                                
#                                 # Grid cells
#                                 for j, val in enumerate(row):
#                                     if val is not None:
#                                         bg, fg = get_color_for_thickness(val)
#                                         cell_size = '35px' if show_vals else '20px'
#                                         font_size = '9px' if show_vals else '0px'
                                        
#                                         with ui.element('td').style(
#                                             f'background: {bg}; color: {fg}; '
#                                             f'width: {cell_size}; height: {cell_size}; '
#                                             f'text-align: center; vertical-align: middle; '
#                                             f'font-size: {font_size}; '
#                                             f'border: 1px solid #e5e7eb;'
#                                         ):
#                                             if show_vals:
#                                                 ui.label(f'{int(val)}')
#                                     else:
#                                         cell_size = '35px' if show_vals else '20px'
#                                         ui.element('td').style(
#                                             f'width: {cell_size}; height: {cell_size}; '
#                                             f'background: #f3f4f6; border: 1px solid #e5e7eb;'
#                                         )
        
#         # Initial build
#         rebuild_grid()
        
#         # Connect switch to rebuild function
#         show_switch.on_value_change(lambda e: rebuild_grid())



# def create_grid_visualization(window_data: dict) -> ui.element:
#     """Create a grid visualization with improved design."""
    
#     # Get data
#     window_grid = window_data.get('window_grid', [])
#     circum_prof = window_data.get('circum_profile', [])
#     axial_prof = window_data.get('axial_profile', [])
    
#     if not window_grid:
#         ui.label('No grid data available').classes('text-gray-500')
#         return
    
#     with ui.column().classes('w-full gap-4'):
        
#         # Compact color legend at top (width based on content)
#         with ui.row().classes('justify-center'):
#             with ui.card().classes('p-2 inline-block'):
#                 ui.label('Thickness Legend (mm)').classes('text-xs font-semibold mb-1')
#                 with ui.row().classes('gap-1'):
#                     for band in DEFAULT_BANDS:
#                         bg = f"#{band.bg}"
#                         fg = f"#{band.fg}" if band.fg else "#000000"
#                         ui.label(f'{band.lo:.0f}-{band.hi:.0f}').classes('px-2 py-1').style(
#                             f'background: {bg}; color: {fg}; font-size: 10px; border-radius: 3px;'
#                         )
        
#         # Toggle switch
#         with ui.row().classes('items-center gap-4 justify-center'):
#             show_switch = ui.switch('Show thickness values', value=False)
        
#         # Grid container
#         grid_container = ui.column().classes('w-full flex justify-center')
        
#         def rebuild_grid():
#             """Clear and rebuild the entire grid."""
#             show_vals = show_switch.value
            
#             # Clear container
#             grid_container.clear()
            
#             # Rebuild grid
#             with grid_container:
#                 with ui.element('div').classes('flex justify-center'):
#                     with ui.element('div').classes('overflow-auto').style('max-height: 600px;'):
#                         with ui.element('table').classes('border-collapse'):
                            
#                             # Header row with empty space then axial profile
#                             with ui.element('tr'):
#                                 # Corner cell
#                                 ui.element('td').style('width: 60px; height: 30px;')
#                                 # Empty spacer column
#                                 ui.element('td').style('width: 15px; height: 30px;')
                                
#                                 # Axial profile values
#                                 for j, val in enumerate(axial_prof):
#                                     if val is not None:
#                                         bg, fg = get_color_for_thickness(val)
#                                         cell_width = '32px' if show_vals else '20px'
#                                         with ui.element('td').style(
#                                             f'background: {bg}; color: {fg}; '
#                                             f'width: {cell_width}; height: 30px; '
#                                             f'text-align: center; vertical-align: middle; '
#                                             f'font-size: 10px; border: 1px solid #e5e7eb; '
#                                             f'writing-mode: vertical-rl; text-orientation: mixed;'
#                                         ):
#                                             ui.html(f'{val:.1f}')
                            
#                             # Empty spacer row
#                             with ui.element('tr'):
#                                 ui.element('td').style('height: 15px;')
#                                 ui.element('td').style('height: 15px;')
#                                 for _ in axial_prof:
#                                     ui.element('td').style('height: 15px;')
                            
#                             # Data rows
#                             for i, row in enumerate(window_grid):
#                                 with ui.element('tr'):
#                                     # Circum profile
#                                     if i < len(circum_prof) and circum_prof[i] is not None:
#                                         bg, fg = get_color_for_thickness(circum_prof[i])
#                                         cell_height = '32px' if show_vals else '20px'
#                                         with ui.element('td').style(
#                                             f'background: {bg}; color: {fg}; '
#                                             f'width: 60px; height: {cell_height}; '
#                                             f'text-align: center; vertical-align: middle; '
#                                             f'font-size: 10px; border: 1px solid #e5e7eb;'
#                                         ):
#                                             ui.html(f'{circum_prof[i]:.1f}')
#                                     else:
#                                         cell_height = '32px' if show_vals else '20px'
#                                         ui.element('td').style(f'width: 60px; height: {cell_height};')
                                    
#                                     # Empty spacer column
#                                     ui.element('td').style(f'width: 15px; height: {cell_height};')
                                    
#                                     # Grid cells
#                                     for j, val in enumerate(row):
#                                         if val is not None:
#                                             bg, fg = get_color_for_thickness(val)
#                                             cell_size = '32px' if show_vals else '20px'
                                            
#                                             with ui.element('td').style(
#                                                 f'background: {bg}; color: {fg}; '
#                                                 f'width: {cell_size}; height: {cell_size}; '
#                                                 f'text-align: center; vertical-align: middle; '
#                                                 f'font-size: 9px; '
#                                                 f'border: 1px solid #e5e7eb;'
#                                             ):
#                                                 if show_vals:
#                                                     ui.label(f'{int(val)}')
#                                         else:
#                                             cell_size = '32px' if show_vals else '20px'
#                                             ui.element('td').style(
#                                                 f'width: {cell_size}; height: {cell_size}; '
#                                                 f'background: #f3f4f6; border: 1px solid #e5e7eb;'
#                                             )
        
#         # Initial build
#         rebuild_grid()
        
#         # Connect switch to rebuild function
#         show_switch.on_value_change(lambda e: rebuild_grid())


def create_grid_visualization(window_data: dict) -> ui.element:
    """Create a grid visualization with improved design."""
    
    # Get data
    window_grid = window_data.get('window_grid', [])
    circum_prof = window_data.get('circum_profile', [])
    axial_prof = window_data.get('axial_profile', [])
    
    if not window_grid:
        ui.label('No grid data available').classes('text-gray-500')
        return
    
    with ui.column().classes('w-full gap-4'):
        
        # Toggle switch and legend on same row
        with ui.row().classes('items-center gap-6 justify-center'):
            # Switch first
            show_switch = ui.switch('Show thickness values', value=False)
            
            # Then legend
            with ui.card().classes('p-2 inline-block'):
                ui.label('Thickness Legend (mm)').classes('text-xs font-semibold mb-1')
                with ui.row().classes('gap-1'):
                    for band in DEFAULT_BANDS:
                        bg = f"#{band.bg}"
                        fg = f"#{band.fg}" if band.fg else "#000000"
                        ui.label(f'{band.lo:.0f}-{band.hi:.0f}').classes('px-2 py-1').style(
                            f'background: {bg}; color: {fg}; font-size: 10px; border-radius: 3px;'
                        )
        
        # Grid container
        grid_container = ui.column().classes('w-full flex justify-center')
        
        def rebuild_grid():
            """Clear and rebuild the entire grid."""
            show_vals = show_switch.value
            
            # Clear container
            grid_container.clear()
            
            # Rebuild grid - SHOW ALL DATA
            with grid_container:
                with ui.element('div').classes('flex justify-center'):
                    with ui.element('div').classes('overflow-auto').style('max-height: 600px;'):
                        with ui.element('table').classes('border-collapse'):
                            
                            # Header row with empty space then axial profile
                            with ui.element('tr'):
                                # Corner cell
                                ui.element('td').style('width: 60px; height: 30px;')
                                # Empty spacer column
                                ui.element('td').style('width: 15px; height: 30px;')
                                
                                # Axial profile values - ALL OF THEM
                                for j, val in enumerate(axial_prof):
                                    if val is not None:
                                        bg, fg = get_color_for_thickness(val)
                                        cell_width = '32px' if show_vals else '20px'
                                        with ui.element('td').style(
                                            f'background: {bg}; color: {fg}; '
                                            f'width: {cell_width}; height: 30px; '
                                            f'text-align: center; vertical-align: middle; '
                                            f'font-size: 10px; border: 1px solid #e5e7eb; '
                                            f'writing-mode: vertical-rl; text-orientation: mixed;'
                                        ):
                                            ui.html(f'{val:.1f}')
                            
                            # Empty spacer row
                            with ui.element('tr'):
                                ui.element('td').style('height: 15px;')
                                ui.element('td').style('height: 15px;')
                                for _ in axial_prof:
                                    ui.element('td').style('height: 15px;')
                            
                            # Data rows - ALL OF THEM
                            for i, row in enumerate(window_grid):
                                with ui.element('tr'):
                                    # Circum profile
                                    if i < len(circum_prof) and circum_prof[i] is not None:
                                        bg, fg = get_color_for_thickness(circum_prof[i])
                                        cell_height = '32px' if show_vals else '20px'
                                        with ui.element('td').style(
                                            f'background: {bg}; color: {fg}; '
                                            f'width: 60px; height: {cell_height}; '
                                            f'text-align: center; vertical-align: middle; '
                                            f'font-size: 10px; border: 1px solid #e5e7eb;'
                                        ):
                                            ui.html(f'{circum_prof[i]:.1f}')
                                    else:
                                        cell_height = '32px' if show_vals else '20px'
                                        ui.element('td').style(f'width: 60px; height: {cell_height};')
                                    
                                    # Empty spacer column
                                    ui.element('td').style(f'width: 15px; height: {cell_height};')
                                    
                                    # Grid cells - ALL OF THEM
                                    for j, val in enumerate(row):
                                        if val is not None:
                                            bg, fg = get_color_for_thickness(val)
                                            cell_size = '32px' if show_vals else '20px'
                                            
                                            with ui.element('td').style(
                                                f'background: {bg}; color: {fg}; '
                                                f'width: {cell_size}; height: {cell_size}; '
                                                f'text-align: center; vertical-align: middle; '
                                                f'font-size: 9px; '
                                                f'border: 1px solid #e5e7eb;'
                                            ):
                                                # if show_vals:
                                                #     ui.label(f'{int(val)}')
                                                if show_vals:
                                                    # Check for NaN before converting to int
                                                    import math
                                                    if not math.isnan(val):
                                                        ui.label(f'{int(val)}')
                                                    else:
                                                        ui.label('-')  # Show dash for NaN values
                                        else:
                                            cell_size = '32px' if show_vals else '20px'
                                            ui.element('td').style(
                                                f'width: {cell_size}; height: {cell_size}; '
                                                f'background: #f3f4f6; border: 1px solid #e5e7eb;'
                                            )
        
        # Initial build
        rebuild_grid()
        
        # Connect switch to rebuild function
        show_switch.on_value_change(lambda e: rebuild_grid())