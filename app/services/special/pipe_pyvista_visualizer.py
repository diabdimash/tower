# app/services/special/pipe_pyvista_visualizer.py
"""
Professional pipe visualization using PyVista.
Provides interactive 3D cylinder with thickness coloring, hover info, and cross-sections.
"""

import numpy as np
from typing import List, Optional, Tuple
from pathlib import Path
import tempfile
import json


def get_thickness_color(thickness_mm: float, nominal_mm: float) -> Tuple[float, float, float]:
    """
    Map thickness to RGB color (0-255 range).
    Uses professional color scale: Red (thin) -> Yellow -> Green -> Blue (thick)
    """
    if thickness_mm is None or np.isnan(thickness_mm) or thickness_mm <= 0:
        return (128, 128, 128)  # Gray for invalid
    
    # Calculate percentage of nominal
    pct = (thickness_mm / nominal_mm) * 100
    
    # Professional color bands matching industry standards
    if pct < 60:
        return (139, 0, 0)      # Dark red - Critical
    elif pct < 70:
        return (220, 20, 60)    # Crimson - Severe
    elif pct < 80:
        return (255, 69, 0)     # Red-Orange - Warning
    elif pct < 87.5:
        return (255, 140, 0)    # Orange - Caution
    elif pct < 94:
        return (255, 215, 0)    # Gold - Marginal
    elif pct < 100:
        return (154, 205, 50)   # Yellow-Green - Acceptable
    elif pct < 106:
        return (34, 139, 34)    # Forest Green - Good
    elif pct < 112:
        return (0, 128, 128)    # Teal - Above nominal
    else:
        return (70, 130, 180)   # Steel Blue - High


def create_pyvista_pipe_html(
    grid_data: List[List[float]], 
    nominal_mm: float,
    inner_radius_mm: float = 100.0,
    output_path: Optional[str] = None
) -> str:
    """
    Create interactive 3D pipe visualization using PyVista.
    Exports as standalone HTML file that can be embedded.
    
    Args:
        grid_data: 2D list [axial_rows][circumferential_cols] of thickness values in mm
        nominal_mm: Nominal wall thickness in mm
        inner_radius_mm: Inner radius of pipe in mm
        output_path: Path to save HTML file (optional, uses temp if None)
        
    Returns:
        Path to generated HTML file
    """
    import pyvista as pv
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    if num_axial == 0 or num_circum == 0:
        raise ValueError("Grid data is empty")
    
    # Dimensions
    axial_spacing = 5.0  # mm per axial position
    total_length = num_axial * axial_spacing
    
    # Create theta and z arrays for cylindrical coordinates
    theta = np.linspace(0, 2 * np.pi, num_circum + 1)  # +1 to close the circle
    z = np.linspace(0, total_length, num_axial)
    
    # Create meshgrid
    theta_grid, z_grid = np.meshgrid(theta, z)
    
    # Initialize arrays for outer radius and thickness values
    outer_radius = np.zeros_like(theta_grid)
    thickness_array = np.zeros((num_axial, num_circum + 1))
    
    # Fill in thickness values (duplicate first column to close circle)
    for i in range(num_axial):
        for j in range(num_circum):
            val = grid_data[i][j]
            if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
                thickness_array[i, j] = nominal_mm  # Use nominal for missing
            else:
                thickness_array[i, j] = val
        # Close the circle
        thickness_array[i, num_circum] = thickness_array[i, 0]
    
    # Calculate outer radius = inner_radius + thickness
    outer_radius = inner_radius_mm + thickness_array
    
    # Convert to Cartesian coordinates
    x = outer_radius * np.cos(theta_grid)
    y = outer_radius * np.sin(theta_grid)
    
    # Create structured grid
    grid = pv.StructuredGrid(z_grid, x, y)
    
    # Add thickness as point data for coloring
    grid.point_data['Wall Thickness (mm)'] = thickness_array.flatten()
    
    # Calculate percentage of nominal
    pct_array = (thickness_array / nominal_mm) * 100
    grid.point_data['% of Nominal'] = pct_array.flatten()
    
    # Add position data for hover
    axial_positions = np.repeat(z[:, np.newaxis], num_circum + 1, axis=1)
    grid.point_data['Axial Position (mm)'] = axial_positions.flatten()
    
    circum_degrees = np.rad2deg(theta_grid)
    grid.point_data['Circumferential (°)'] = circum_degrees.flatten()
    
    # Create the plotter
    plotter = pv.Plotter(off_screen=True)
    
    # Add the pipe mesh with thickness coloring
    plotter.add_mesh(
        grid,
        scalars='Wall Thickness (mm)',
        cmap='RdYlGn',  # Red -> Yellow -> Green
        clim=[nominal_mm * 0.6, nominal_mm * 1.1],
        show_edges=False,
        lighting=True,
        smooth_shading=True,
        scalar_bar_args={
            'title': 'Wall Thickness (mm)',
            'title_font_size': 16,
            'label_font_size': 14,
            'shadow': True,
            'n_labels': 6,
            'italic': False,
            'fmt': '%.2f',
            'font_family': 'arial',
            'vertical': True,
        }
    )
    
    # Add axes
    plotter.add_axes(
        xlabel='Axial (mm)',
        ylabel='X (mm)', 
        zlabel='Y (mm)',
        line_width=2
    )
    
    # Set camera position for good initial view
    plotter.camera_position = [
        (total_length * 1.5, -inner_radius_mm * 3, inner_radius_mm * 2),  # Camera position
        (total_length * 0.5, 0, 0),  # Focal point
        (0, 0, 1)  # Up vector
    ]
    
    # Add title
    plotter.add_title(
        f'Pipe Wall Thickness Distribution\n'
        f'Grid: {num_axial} × {num_circum} | Nominal: {nominal_mm:.2f} mm | '
        f'Inner Ø: {inner_radius_mm * 2:.1f} mm',
        font_size=12
    )
    
    # Determine output path
    if output_path is None:
        temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
        temp_dir.mkdir(exist_ok=True)
        output_path = str(temp_dir / f'pipe_3d_{id(grid_data)}.html')
    
    # Export to HTML
    plotter.export_html(output_path)
    plotter.close()
    
    return output_path


def create_pyvista_cross_section_html(
    grid_data: List[List[float]], 
    nominal_mm: float,
    inner_radius_mm: float = 100.0,
    axial_position: int = None,
    output_path: Optional[str] = None
) -> str:
    """
    Create cross-section view at a specific axial position.
    Shows the pipe wall profile as a ring with thickness coloring.
    
    Args:
        grid_data: 2D list of thickness values
        nominal_mm: Nominal wall thickness
        inner_radius_mm: Inner radius of pipe
        axial_position: Axial index for cross-section (default: middle)
        output_path: Path to save HTML file
        
    Returns:
        Path to generated HTML file
    """
    import pyvista as pv
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    if axial_position is None:
        axial_position = num_axial // 2
    
    axial_position = max(0, min(axial_position, num_axial - 1))
    
    # Get thickness values at this position
    row_data = grid_data[axial_position]
    
    # Create ring geometry
    theta = np.linspace(0, 2 * np.pi, num_circum + 1)
    
    # Inner and outer points
    inner_points = []
    outer_points = []
    thickness_values = []
    
    for j in range(num_circum + 1):
        idx = j % num_circum
        val = row_data[idx]
        if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
            val = nominal_mm
        
        thickness_values.append(val)
        
        angle = theta[j]
        inner_r = inner_radius_mm
        outer_r = inner_radius_mm + val
        
        inner_points.append([inner_r * np.cos(angle), inner_r * np.sin(angle), 0])
        outer_points.append([outer_r * np.cos(angle), outer_r * np.sin(angle), 0])
    
    # Create faces for the ring (quads between inner and outer)
    points = inner_points + outer_points
    points = np.array(points)
    
    faces = []
    n = num_circum + 1
    for j in range(num_circum):
        # Quad: inner[j], inner[j+1], outer[j+1], outer[j]
        faces.append([4, j, j + 1, n + j + 1, n + j])
    
    # Create mesh
    mesh = pv.PolyData(points, faces=faces)
    
    # Add thickness as cell data
    cell_thickness = []
    for j in range(num_circum):
        cell_thickness.append((thickness_values[j] + thickness_values[j + 1]) / 2)
    mesh.cell_data['Thickness (mm)'] = np.array(cell_thickness)
    
    # Create plotter
    plotter = pv.Plotter(off_screen=True)
    
    plotter.add_mesh(
        mesh,
        scalars='Thickness (mm)',
        cmap='RdYlGn',
        clim=[nominal_mm * 0.6, nominal_mm * 1.1],
        show_edges=True,
        edge_color='gray',
        line_width=0.5,
        lighting=True,
        scalar_bar_args={
            'title': 'Wall Thickness (mm)',
            'title_font_size': 14,
            'label_font_size': 12,
            'vertical': False,
            'position_x': 0.2,
            'position_y': 0.05,
            'width': 0.6,
        }
    )
    
    # Add inner circle reference
    inner_circle = pv.Circle(inner_radius_mm, resolution=100)
    plotter.add_mesh(inner_circle, color='white', line_width=2, style='wireframe')
    
    # Add nominal outer circle reference
    nominal_outer = pv.Circle(inner_radius_mm + nominal_mm, resolution=100)
    plotter.add_mesh(nominal_outer, color='cyan', line_width=1, style='wireframe', opacity=0.5)
    
    # Camera - looking down the pipe axis
    plotter.camera_position = 'xy'
    plotter.camera.zoom(0.8)
    
    # Add title
    axial_mm = axial_position * 5.0  # 5mm per position
    plotter.add_title(
        f'Cross-Section at Axial Position {axial_position} ({axial_mm:.0f} mm)\n'
        f'Nominal: {nominal_mm:.2f} mm | Inner Radius: {inner_radius_mm:.1f} mm',
        font_size=12
    )
    
    # Add angle markers
    for angle_deg in [0, 90, 180, 270]:
        angle_rad = np.deg2rad(angle_deg)
        r = inner_radius_mm + nominal_mm * 1.5
        x, y = r * np.cos(angle_rad), r * np.sin(angle_rad)
        plotter.add_point_labels(
            [[x, y, 0]], 
            [f'{angle_deg}°'],
            font_size=12,
            text_color='white',
            shape_opacity=0.6
        )
    
    # Output path
    if output_path is None:
        temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
        temp_dir.mkdir(exist_ok=True)
        output_path = str(temp_dir / f'cross_section_{axial_position}.html')
    
    plotter.export_html(output_path)
    plotter.close()
    
    return output_path


def create_2d_heatmap_html(
    grid_data: List[List[float]], 
    nominal_mm: float,
    output_path: Optional[str] = None,
    c_spacing_deg: float = None,  # Circumferential spacing in degrees
    s_spacing_mm: float = None,   # Axial spacing in mm
) -> str:
    """
    Create 2D "unwrapped" heatmap view of pipe thickness.
    Shows exact grid cells with real spacing. Blank cells shown as white/gray.
    
    Args:
        grid_data: 2D list of thickness values [axial][circumferential]
        nominal_mm: Nominal wall thickness
        output_path: Path to save HTML file
        c_spacing_deg: Circumferential spacing per cell in degrees
        s_spacing_mm: Axial spacing per cell in mm
        
    Returns:
        Path to generated HTML file
    """
    import plotly.graph_objects as go
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    # Calculate spacing if not provided
    if c_spacing_deg is None:
        c_spacing_deg = 360.0 / num_circum
    if s_spacing_mm is None:
        s_spacing_mm = 5.0  # Default 5mm per axial position
    
    # Convert to numpy array - keep NaN for blanks
    z_data = np.full((num_axial, num_circum), np.nan)
    for i in range(num_axial):
        for j in range(num_circum):
            val = grid_data[i][j]
            if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
                z_data[i, j] = val
    
    # Axes - cell edges (not centers)
    x_degrees = np.array([c_spacing_deg * j for j in range(num_circum)])
    y_axial = np.array([s_spacing_mm * i for i in range(num_axial)])
    
    # Count blanks and valid
    total_cells = num_axial * num_circum
    valid_cells = np.sum(~np.isnan(z_data))
    blank_cells = total_cells - valid_cells
    
    # Custom hover text - simple ASCII to avoid encoding issues
    hover_text = []
    for i in range(num_axial):
        row_text = []
        for j in range(num_circum):
            val = z_data[i, j]
            c_pos = x_degrees[j]
            s_pos = y_axial[i]
            if np.isnan(val):
                row_text.append(
                    f'C: {c_pos:.1f} deg\n'
                    f'S: {s_pos:.1f} mm\n'
                    f'BLANK'
                )
            else:
                pct = (val / nominal_mm) * 100
                if pct < 70:
                    status = 'CRITICAL'
                elif pct < 80:
                    status = 'WARNING'
                elif pct < 90:
                    status = 'CAUTION'
                else:
                    status = 'OK'
                row_text.append(
                    f'C: {c_pos:.1f} deg\n'
                    f'S: {s_pos:.1f} mm\n'
                    f'Thickness: {val:.3f} mm\n'
                    f'{pct:.1f}% of nominal\n'
                    f'Status: {status}'
                )
        hover_text.append(row_text)
    
    # Create heatmap - xgap/ygap create visible cell boundaries
    fig = go.Figure(data=go.Heatmap(
        z=z_data,
        x=x_degrees,
        y=y_axial,
        colorscale=[
            [0.0, 'rgb(139,0,0)'],      # Dark red - Critical <60%
            [0.25, 'rgb(255,69,0)'],    # Red-Orange - 60-75%
            [0.45, 'rgb(255,215,0)'],   # Gold - 75-90%
            [0.55, 'rgb(154,205,50)'],  # Yellow-Green - 90-100%
            [0.7, 'rgb(34,139,34)'],    # Forest Green - 100-106%
            [1.0, 'rgb(0,100,0)'],      # Dark Green - >106%
        ],
        zmin=nominal_mm * 0.6,
        zmax=nominal_mm * 1.1,
        colorbar=dict(
            title=dict(text='Thickness (mm)', side='right'),
            tickformat='.2f',
            tickvals=[nominal_mm * x for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]],
            ticktext=[f'{nominal_mm*x:.2f}mm ({x*100:.0f}%)' for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]]
        ),
        text=hover_text,
        hoverinfo='text',
        xgap=1,  # 1px gap between cells
        ygap=1,
        showscale=True
    ))
    
    # Add vertical lines at major positions (every 45°)
    for deg in [0, 45, 90, 135, 180, 225, 270, 315]:
        fig.add_vline(x=deg, line_width=2, line_color='rgba(0,0,0,0.5)', line_dash='solid')
    
    # Add horizontal lines at regular intervals
    s_line_interval = max(s_spacing_mm * 10, 50)  # Every 10 cells or 50mm
    for s in np.arange(0, num_axial * s_spacing_mm, s_line_interval):
        fig.add_hline(y=s, line_width=1, line_color='rgba(0,0,0,0.3)', line_dash='dot')
    
    fig.update_layout(
        title=dict(
            text=f'Unwrapped Pipe View - Wall Thickness<br>'
                 f'<span style="font-size:12px">'
                 f'Grid: {num_axial} x {num_circum} cells ({valid_cells:,} valid, {blank_cells:,} blank) | '
                 f'C: {c_spacing_deg:.2f} deg/cell | S: {s_spacing_mm:.1f}mm/cell | '
                 f'Nominal: {nominal_mm:.2f}mm</span>',
            x=0.5
        ),
        xaxis=dict(
            title='Circumferential Position C (deg)',
            tickmode='linear',
            tick0=0,
            dtick=45,
            range=[-c_spacing_deg/2, 360 + c_spacing_deg/2],
            showgrid=True,
            gridcolor='rgba(0,0,0,0.1)'
        ),
        yaxis=dict(
            title='Axial Position S (mm)',
            autorange='reversed',  # 0 at top
            showgrid=True,
            gridcolor='rgba(0,0,0,0.1)'
        ),
        height=max(600, min(900, num_axial * 3)),  # Scale height with data
        margin=dict(l=80, r=100, t=100, b=80),
        plot_bgcolor='rgb(240,240,240)'  # Light gray background for blank cells
    )
    
    # Config for better zoom
    config = {
        'scrollZoom': True,
        'displayModeBar': True,
    }
    
    # Output path
    if output_path is None:
        temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
        temp_dir.mkdir(exist_ok=True)
        output_path = str(temp_dir / f'heatmap_{id(grid_data)}.html')
    
    fig.write_html(output_path, include_plotlyjs='cdn', config=config)
    
    return output_path


def create_plotly_3d_pipe_html(
    grid_data: List[List[float]], 
    nominal_mm: float,
    inner_radius_mm: float = 100.0,
    output_path: Optional[str] = None,
    c_spacing_deg: float = None,  # Circumferential spacing in degrees
    s_spacing_mm: float = None,   # Axial spacing in mm
) -> str:
    """
    Create interactive 3D pipe using Plotly showing exact grid cells.
    
    Args:
        grid_data: 2D list of thickness values [axial][circumferential]
        nominal_mm: Nominal wall thickness
        inner_radius_mm: Inner radius of pipe
        output_path: Path to save HTML file
        c_spacing_deg: Circumferential spacing per cell in degrees (auto-calculated if None)
        s_spacing_mm: Axial spacing per cell in mm (auto-calculated if None)
        
    Returns:
        Path to generated HTML file
    """
    import plotly.graph_objects as go
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    # Calculate spacing if not provided
    if c_spacing_deg is None:
        c_spacing_deg = 360.0 / num_circum
    if s_spacing_mm is None:
        s_spacing_mm = 5.0  # Default 5mm per axial position
    
    total_length = num_axial * s_spacing_mm
    
    # Create coordinate arrays - exact grid positions
    theta = np.array([c_spacing_deg * j * np.pi / 180.0 for j in range(num_circum + 1)])
    z_positions = np.array([i * s_spacing_mm for i in range(num_axial)])
    
    # Create meshgrid
    theta_grid, z_grid = np.meshgrid(theta, z_positions)
    
    # Get thickness values - keep NaN for blanks
    thickness_array = np.full((num_axial, num_circum + 1), np.nan)
    for i in range(num_axial):
        for j in range(num_circum):
            val = grid_data[i][j]
            if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
                thickness_array[i, j] = val
        # Close circle
        thickness_array[i, num_circum] = thickness_array[i, 0]
    
    # Fixed outer radius for visualization (color shows thickness)
    outer_radius = inner_radius_mm + nominal_mm
    
    # Convert to Cartesian
    x = outer_radius * np.cos(theta_grid)
    y = outer_radius * np.sin(theta_grid)
    z = z_grid
    
    # Custom hover text - using simple ASCII only to avoid encoding issues
    hover_text = []
    for i in range(num_axial):
        row_text = []
        for j in range(num_circum + 1):
            jj = j % num_circum
            angle_deg = c_spacing_deg * jj
            axial_mm = i * s_spacing_mm
            thick = thickness_array[i, j]
            if np.isnan(thick):
                row_text.append(
                    f'C: {angle_deg:.1f} deg\n'
                    f'S: {axial_mm:.1f} mm\n'
                    f'BLANK'
                )
            else:
                pct = (thick / nominal_mm) * 100
                row_text.append(
                    f'C: {angle_deg:.1f} deg\n'
                    f'S: {axial_mm:.1f} mm\n'
                    f'Thickness: {thick:.3f} mm\n'
                    f'{pct:.1f}% of nominal'
                )
        hover_text.append(row_text)
    
    fig = go.Figure()
    
    # Main surface - NaN values will show as gaps
    fig.add_trace(go.Surface(
        x=x,
        y=y,
        z=z,
        surfacecolor=thickness_array,
        colorscale=[
            [0.0, 'rgb(139,0,0)'],      # Dark red - Critical <60%
            [0.25, 'rgb(255,69,0)'],    # Red-Orange - 60-75%
            [0.45, 'rgb(255,215,0)'],   # Gold - 75-90%
            [0.55, 'rgb(154,205,50)'],  # Yellow-Green - 90-100%
            [0.7, 'rgb(34,139,34)'],    # Forest Green - 100-106%
            [1.0, 'rgb(0,100,0)'],      # Dark Green - >106%
        ],
        cmin=nominal_mm * 0.6,
        cmax=nominal_mm * 1.1,
        colorbar=dict(
            title=dict(text='Thickness (mm)', side='right'),
            tickformat='.2f',
            len=0.75,
            tickvals=[nominal_mm * x for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]],
            ticktext=[f'{x*100:.0f}%' for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]]
        ),
        text=hover_text,
        hoverinfo='text',
        lighting=dict(ambient=0.7, diffuse=0.8, specular=0.1, roughness=0.9),
        connectgaps=False  # Show gaps for blank cells
    ))
    
    # Add grid lines - every cell boundary
    line_color = 'rgba(0,0,0,0.4)'
    
    # Axial lines (along pipe length) - one per circumferential position
    step_c = max(1, num_circum // 36)  # At least every 10 degrees
    for j in range(0, num_circum + 1, step_c):
        fig.add_trace(go.Scatter3d(
            x=x[:, j], y=y[:, j], z=z[:, j],
            mode='lines',
            line=dict(color=line_color, width=1),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Circumferential lines (rings) - one per axial position
    step_s = max(1, num_axial // 50)
    for i in range(0, num_axial, step_s):
        fig.add_trace(go.Scatter3d(
            x=x[i, :], y=y[i, :], z=z[i, :],
            mode='lines',
            line=dict(color=line_color, width=1),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Layout - no zoom limits for close inspection
    fig.update_layout(
        title=dict(
            text=f'3D Pipe Wall Thickness<br>'
                 f'<span style="font-size:12px">Grid: {num_axial} x {num_circum} cells | '
                 f'C spacing: {c_spacing_deg:.2f} deg | S spacing: {s_spacing_mm:.1f}mm | '
                 f'Nominal: {nominal_mm:.2f}mm</span>',
            x=0.5
        ),
        scene=dict(
            xaxis=dict(title='X (mm)', showgrid=True, gridcolor='lightgray'),
            yaxis=dict(title='Y (mm)', showgrid=True, gridcolor='lightgray'),
            zaxis=dict(title='Axial Position (mm)', showgrid=True, gridcolor='lightgray'),
            aspectmode='data',
            camera=dict(
                eye=dict(x=1.2, y=1.2, z=0.5),
                projection=dict(type='perspective')
            ),
            dragmode='orbit'
        ),
        height=750,
        margin=dict(l=0, r=0, t=80, b=0)
    )
    
    # Add config for better interactivity
    config = {
        'scrollZoom': True,
        'displayModeBar': True,
        'modeBarButtonsToAdd': ['orbitRotation', 'tableRotation', 'resetCameraDefault3d'],
    }
    
    # Output path
    if output_path is None:
        temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
        temp_dir.mkdir(exist_ok=True)
        output_path = str(temp_dir / f'pipe_plotly_{id(grid_data)}.html')
    
    fig.write_html(output_path, include_plotlyjs='cdn', config=config)
    
    return output_path


def generate_thickness_report(
    grid_data: List[List[float]], 
    nominal_mm: float,
    inner_radius_mm: float = 100.0
) -> dict:
    """
    Generate summary statistics for the thickness data.
    
    Returns:
        Dictionary with statistics and critical areas
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    # Flatten valid values
    valid_values = []
    critical_locations = []  # (axial, circum, thickness, pct)
    
    for i in range(num_axial):
        for j in range(num_circum):
            val = grid_data[i][j]
            if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
                valid_values.append(val)
                pct = (val / nominal_mm) * 100
                if pct < 80:  # Below 80% is concerning
                    critical_locations.append({
                        'axial_idx': i,
                        'circum_idx': j,
                        'axial_mm': i * 5.0,
                        'circum_deg': (j / num_circum) * 360,
                        'thickness_mm': val,
                        'pct_nominal': pct
                    })
    
    if not valid_values:
        return {'error': 'No valid thickness values found'}
    
    values = np.array(valid_values)
    
    # Sort critical locations by severity
    critical_locations.sort(key=lambda x: x['pct_nominal'])
    
    return {
        'grid_size': {'axial': num_axial, 'circumferential': num_circum},
        'total_points': num_axial * num_circum,
        'valid_points': len(valid_values),
        'nominal_mm': nominal_mm,
        'inner_radius_mm': inner_radius_mm,
        'statistics': {
            'min': float(np.min(values)),
            'max': float(np.max(values)),
            'mean': float(np.mean(values)),
            'std': float(np.std(values)),
            'median': float(np.median(values)),
            'min_pct': float((np.min(values) / nominal_mm) * 100),
            'max_pct': float((np.max(values) / nominal_mm) * 100),
            'mean_pct': float((np.mean(values) / nominal_mm) * 100),
        },
        'critical_areas': critical_locations[:20],  # Top 20 worst spots
        'severity_counts': {
            'critical_below_70': sum(1 for v in values if (v / nominal_mm) * 100 < 70),
            'warning_70_80': sum(1 for v in values if 70 <= (v / nominal_mm) * 100 < 80),
            'caution_80_90': sum(1 for v in values if 80 <= (v / nominal_mm) * 100 < 90),
            'acceptable_90_100': sum(1 for v in values if 90 <= (v / nominal_mm) * 100 < 100),
            'nominal_100_110': sum(1 for v in values if 100 <= (v / nominal_mm) * 100 < 110),
            'above_110': sum(1 for v in values if (v / nominal_mm) * 100 >= 110),
        }
    }
















































# # app/services/special/pipe_pyvista_visualizer.py
# """
# Professional pipe visualization using PyVista.
# Provides interactive 3D cylinder with thickness coloring, hover info, and cross-sections.
# """

# import numpy as np
# from typing import List, Optional, Tuple
# from pathlib import Path
# import tempfile
# import json


# def get_thickness_color(thickness_mm: float, nominal_mm: float) -> Tuple[float, float, float]:
#     """
#     Map thickness to RGB color (0-255 range).
#     Uses professional color scale: Red (thin) -> Yellow -> Green -> Blue (thick)
#     """
#     if thickness_mm is None or np.isnan(thickness_mm) or thickness_mm <= 0:
#         return (128, 128, 128)  # Gray for invalid
    
#     # Calculate percentage of nominal
#     pct = (thickness_mm / nominal_mm) * 100
    
#     # Professional color bands matching industry standards
#     if pct < 60:
#         return (139, 0, 0)      # Dark red - Critical
#     elif pct < 70:
#         return (220, 20, 60)    # Crimson - Severe
#     elif pct < 80:
#         return (255, 69, 0)     # Red-Orange - Warning
#     elif pct < 87.5:
#         return (255, 140, 0)    # Orange - Caution
#     elif pct < 94:
#         return (255, 215, 0)    # Gold - Marginal
#     elif pct < 100:
#         return (154, 205, 50)   # Yellow-Green - Acceptable
#     elif pct < 106:
#         return (34, 139, 34)    # Forest Green - Good
#     elif pct < 112:
#         return (0, 128, 128)    # Teal - Above nominal
#     else:
#         return (70, 130, 180)   # Steel Blue - High


# def create_pyvista_pipe_html(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     inner_radius_mm: float = 100.0,
#     output_path: Optional[str] = None
# ) -> str:
#     """
#     Create interactive 3D pipe visualization using PyVista.
#     Exports as standalone HTML file that can be embedded.
    
#     Args:
#         grid_data: 2D list [axial_rows][circumferential_cols] of thickness values in mm
#         nominal_mm: Nominal wall thickness in mm
#         inner_radius_mm: Inner radius of pipe in mm
#         output_path: Path to save HTML file (optional, uses temp if None)
        
#     Returns:
#         Path to generated HTML file
#     """
#     import pyvista as pv
    
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     if num_axial == 0 or num_circum == 0:
#         raise ValueError("Grid data is empty")
    
#     # Dimensions
#     axial_spacing = 5.0  # mm per axial position
#     total_length = num_axial * axial_spacing
    
#     # Create theta and z arrays for cylindrical coordinates
#     theta = np.linspace(0, 2 * np.pi, num_circum + 1)  # +1 to close the circle
#     z = np.linspace(0, total_length, num_axial)
    
#     # Create meshgrid
#     theta_grid, z_grid = np.meshgrid(theta, z)
    
#     # Initialize arrays for outer radius and thickness values
#     outer_radius = np.zeros_like(theta_grid)
#     thickness_array = np.zeros((num_axial, num_circum + 1))
    
#     # Fill in thickness values (duplicate first column to close circle)
#     for i in range(num_axial):
#         for j in range(num_circum):
#             val = grid_data[i][j]
#             if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
#                 thickness_array[i, j] = nominal_mm  # Use nominal for missing
#             else:
#                 thickness_array[i, j] = val
#         # Close the circle
#         thickness_array[i, num_circum] = thickness_array[i, 0]
    
#     # Calculate outer radius = inner_radius + thickness
#     outer_radius = inner_radius_mm + thickness_array
    
#     # Convert to Cartesian coordinates
#     x = outer_radius * np.cos(theta_grid)
#     y = outer_radius * np.sin(theta_grid)
    
#     # Create structured grid
#     grid = pv.StructuredGrid(z_grid, x, y)
    
#     # Add thickness as point data for coloring
#     grid.point_data['Wall Thickness (mm)'] = thickness_array.flatten()
    
#     # Calculate percentage of nominal
#     pct_array = (thickness_array / nominal_mm) * 100
#     grid.point_data['% of Nominal'] = pct_array.flatten()
    
#     # Add position data for hover
#     axial_positions = np.repeat(z[:, np.newaxis], num_circum + 1, axis=1)
#     grid.point_data['Axial Position (mm)'] = axial_positions.flatten()
    
#     circum_degrees = np.rad2deg(theta_grid)
#     grid.point_data['Circumferential (°)'] = circum_degrees.flatten()
    
#     # Create the plotter
#     plotter = pv.Plotter(off_screen=True)
    
#     # Add the pipe mesh with thickness coloring
#     plotter.add_mesh(
#         grid,
#         scalars='Wall Thickness (mm)',
#         cmap='RdYlGn',  # Red -> Yellow -> Green
#         clim=[nominal_mm * 0.6, nominal_mm * 1.1],
#         show_edges=False,
#         lighting=True,
#         smooth_shading=True,
#         scalar_bar_args={
#             'title': 'Wall Thickness (mm)',
#             'title_font_size': 16,
#             'label_font_size': 14,
#             'shadow': True,
#             'n_labels': 6,
#             'italic': False,
#             'fmt': '%.2f',
#             'font_family': 'arial',
#             'vertical': True,
#         }
#     )
    
#     # Add axes
#     plotter.add_axes(
#         xlabel='Axial (mm)',
#         ylabel='X (mm)', 
#         zlabel='Y (mm)',
#         line_width=2
#     )
    
#     # Set camera position for good initial view
#     plotter.camera_position = [
#         (total_length * 1.5, -inner_radius_mm * 3, inner_radius_mm * 2),  # Camera position
#         (total_length * 0.5, 0, 0),  # Focal point
#         (0, 0, 1)  # Up vector
#     ]
    
#     # Add title
#     plotter.add_title(
#         f'Pipe Wall Thickness Distribution\n'
#         f'Grid: {num_axial} × {num_circum} | Nominal: {nominal_mm:.2f} mm | '
#         f'Inner Ø: {inner_radius_mm * 2:.1f} mm',
#         font_size=12
#     )
    
#     # Determine output path
#     if output_path is None:
#         temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
#         temp_dir.mkdir(exist_ok=True)
#         output_path = str(temp_dir / f'pipe_3d_{id(grid_data)}.html')
    
#     # Export to HTML
#     plotter.export_html(output_path)
#     plotter.close()
    
#     return output_path


# def create_pyvista_cross_section_html(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     inner_radius_mm: float = 100.0,
#     axial_position: int = None,
#     output_path: Optional[str] = None
# ) -> str:
#     """
#     Create cross-section view at a specific axial position.
#     Shows the pipe wall profile as a ring with thickness coloring.
    
#     Args:
#         grid_data: 2D list of thickness values
#         nominal_mm: Nominal wall thickness
#         inner_radius_mm: Inner radius of pipe
#         axial_position: Axial index for cross-section (default: middle)
#         output_path: Path to save HTML file
        
#     Returns:
#         Path to generated HTML file
#     """
#     import pyvista as pv
    
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     if axial_position is None:
#         axial_position = num_axial // 2
    
#     axial_position = max(0, min(axial_position, num_axial - 1))
    
#     # Get thickness values at this position
#     row_data = grid_data[axial_position]
    
#     # Create ring geometry
#     theta = np.linspace(0, 2 * np.pi, num_circum + 1)
    
#     # Inner and outer points
#     inner_points = []
#     outer_points = []
#     thickness_values = []
    
#     for j in range(num_circum + 1):
#         idx = j % num_circum
#         val = row_data[idx]
#         if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
#             val = nominal_mm
        
#         thickness_values.append(val)
        
#         angle = theta[j]
#         inner_r = inner_radius_mm
#         outer_r = inner_radius_mm + val
        
#         inner_points.append([inner_r * np.cos(angle), inner_r * np.sin(angle), 0])
#         outer_points.append([outer_r * np.cos(angle), outer_r * np.sin(angle), 0])
    
#     # Create faces for the ring (quads between inner and outer)
#     points = inner_points + outer_points
#     points = np.array(points)
    
#     faces = []
#     n = num_circum + 1
#     for j in range(num_circum):
#         # Quad: inner[j], inner[j+1], outer[j+1], outer[j]
#         faces.append([4, j, j + 1, n + j + 1, n + j])
    
#     # Create mesh
#     mesh = pv.PolyData(points, faces=faces)
    
#     # Add thickness as cell data
#     cell_thickness = []
#     for j in range(num_circum):
#         cell_thickness.append((thickness_values[j] + thickness_values[j + 1]) / 2)
#     mesh.cell_data['Thickness (mm)'] = np.array(cell_thickness)
    
#     # Create plotter
#     plotter = pv.Plotter(off_screen=True)
    
#     plotter.add_mesh(
#         mesh,
#         scalars='Thickness (mm)',
#         cmap='RdYlGn',
#         clim=[nominal_mm * 0.6, nominal_mm * 1.1],
#         show_edges=True,
#         edge_color='gray',
#         line_width=0.5,
#         lighting=True,
#         scalar_bar_args={
#             'title': 'Wall Thickness (mm)',
#             'title_font_size': 14,
#             'label_font_size': 12,
#             'vertical': False,
#             'position_x': 0.2,
#             'position_y': 0.05,
#             'width': 0.6,
#         }
#     )
    
#     # Add inner circle reference
#     inner_circle = pv.Circle(inner_radius_mm, resolution=100)
#     plotter.add_mesh(inner_circle, color='white', line_width=2, style='wireframe')
    
#     # Add nominal outer circle reference
#     nominal_outer = pv.Circle(inner_radius_mm + nominal_mm, resolution=100)
#     plotter.add_mesh(nominal_outer, color='cyan', line_width=1, style='wireframe', opacity=0.5)
    
#     # Camera - looking down the pipe axis
#     plotter.camera_position = 'xy'
#     plotter.camera.zoom(0.8)
    
#     # Add title
#     axial_mm = axial_position * 5.0  # 5mm per position
#     plotter.add_title(
#         f'Cross-Section at Axial Position {axial_position} ({axial_mm:.0f} mm)\n'
#         f'Nominal: {nominal_mm:.2f} mm | Inner Radius: {inner_radius_mm:.1f} mm',
#         font_size=12
#     )
    
#     # Add angle markers
#     for angle_deg in [0, 90, 180, 270]:
#         angle_rad = np.deg2rad(angle_deg)
#         r = inner_radius_mm + nominal_mm * 1.5
#         x, y = r * np.cos(angle_rad), r * np.sin(angle_rad)
#         plotter.add_point_labels(
#             [[x, y, 0]], 
#             [f'{angle_deg}°'],
#             font_size=12,
#             text_color='white',
#             shape_opacity=0.6
#         )
    
#     # Output path
#     if output_path is None:
#         temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
#         temp_dir.mkdir(exist_ok=True)
#         output_path = str(temp_dir / f'cross_section_{axial_position}.html')
    
#     plotter.export_html(output_path)
#     plotter.close()
    
#     return output_path


# def create_2d_heatmap_html(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     output_path: Optional[str] = None,
#     c_spacing_deg: float = None,  # Circumferential spacing in degrees
#     s_spacing_mm: float = None,   # Axial spacing in mm
# ) -> str:
#     """
#     Create 2D "unwrapped" heatmap view of pipe thickness.
#     Shows exact grid cells with real spacing. Blank cells shown as white/gray.
    
#     Args:
#         grid_data: 2D list of thickness values [axial][circumferential]
#         nominal_mm: Nominal wall thickness
#         output_path: Path to save HTML file
#         c_spacing_deg: Circumferential spacing per cell in degrees
#         s_spacing_mm: Axial spacing per cell in mm
        
#     Returns:
#         Path to generated HTML file
#     """
#     import plotly.graph_objects as go
    
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     # Calculate spacing if not provided
#     if c_spacing_deg is None:
#         c_spacing_deg = 360.0 / num_circum
#     if s_spacing_mm is None:
#         s_spacing_mm = 5.0  # Default 5mm per axial position
    
#     # Convert to numpy array - keep NaN for blanks
#     z_data = np.full((num_axial, num_circum), np.nan)
#     for i in range(num_axial):
#         for j in range(num_circum):
#             val = grid_data[i][j]
#             if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
#                 z_data[i, j] = val
    
#     # Axes - cell edges (not centers)
#     x_degrees = np.array([c_spacing_deg * j for j in range(num_circum)])
#     y_axial = np.array([s_spacing_mm * i for i in range(num_axial)])
    
#     # Count blanks and valid
#     total_cells = num_axial * num_circum
#     valid_cells = np.sum(~np.isnan(z_data))
#     blank_cells = total_cells - valid_cells
    
#     # Custom hover text - simple ASCII to avoid encoding issues
#     hover_text = []
#     for i in range(num_axial):
#         row_text = []
#         for j in range(num_circum):
#             val = z_data[i, j]
#             c_pos = x_degrees[j]
#             s_pos = y_axial[i]
#             if np.isnan(val):
#                 row_text.append(
#                     f'C: {c_pos:.1f} deg\n'
#                     f'S: {s_pos:.1f} mm\n'
#                     f'BLANK'
#                 )
#             else:
#                 pct = (val / nominal_mm) * 100
#                 if pct < 70:
#                     status = 'CRITICAL'
#                 elif pct < 80:
#                     status = 'WARNING'
#                 elif pct < 90:
#                     status = 'CAUTION'
#                 else:
#                     status = 'OK'
#                 row_text.append(
#                     f'C: {c_pos:.1f} deg\n'
#                     f'S: {s_pos:.1f} mm\n'
#                     f'Thickness: {val:.3f} mm\n'
#                     f'{pct:.1f}% of nominal\n'
#                     f'Status: {status}'
#                 )
#         hover_text.append(row_text)
    
#     # Create heatmap - xgap/ygap create visible cell boundaries
#     fig = go.Figure(data=go.Heatmap(
#         z=z_data,
#         x=x_degrees,
#         y=y_axial,
#         colorscale=[
#             [0.0, 'rgb(139,0,0)'],      # Dark red - Critical <60%
#             [0.25, 'rgb(255,69,0)'],    # Red-Orange - 60-75%
#             [0.45, 'rgb(255,215,0)'],   # Gold - 75-90%
#             [0.55, 'rgb(154,205,50)'],  # Yellow-Green - 90-100%
#             [0.7, 'rgb(34,139,34)'],    # Forest Green - 100-106%
#             [1.0, 'rgb(0,100,0)'],      # Dark Green - >106%
#         ],
#         zmin=nominal_mm * 0.6,
#         zmax=nominal_mm * 1.1,
#         colorbar=dict(
#             title=dict(text='Thickness (mm)', side='right'),
#             tickformat='.2f',
#             tickvals=[nominal_mm * x for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]],
#             ticktext=[f'{nominal_mm*x:.2f}mm ({x*100:.0f}%)' for x in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]]
#         ),
#         text=hover_text,
#         hoverinfo='text',
#         xgap=1,  # 1px gap between cells
#         ygap=1,
#         showscale=True
#     ))
    
#     # Add vertical lines at major positions (every 45°)
#     for deg in [0, 45, 90, 135, 180, 225, 270, 315]:
#         fig.add_vline(x=deg, line_width=2, line_color='rgba(0,0,0,0.5)', line_dash='solid')
    
#     # Add horizontal lines at regular intervals
#     s_line_interval = max(s_spacing_mm * 10, 50)  # Every 10 cells or 50mm
#     for s in np.arange(0, num_axial * s_spacing_mm, s_line_interval):
#         fig.add_hline(y=s, line_width=1, line_color='rgba(0,0,0,0.3)', line_dash='dot')
    
#     fig.update_layout(
#         title=dict(
#             text=f'Unwrapped Pipe View - Wall Thickness<br>'
#                  f'<span style="font-size:12px">'
#                  f'Grid: {num_axial} x {num_circum} cells ({valid_cells:,} valid, {blank_cells:,} blank) | '
#                  f'C: {c_spacing_deg:.2f} deg/cell | S: {s_spacing_mm:.1f}mm/cell | '
#                  f'Nominal: {nominal_mm:.2f}mm</span>',
#             x=0.5
#         ),
#         xaxis=dict(
#             title='Circumferential Position C (deg)',
#             tickmode='linear',
#             tick0=0,
#             dtick=45,
#             range=[-c_spacing_deg/2, 360 + c_spacing_deg/2],
#             showgrid=True,
#             gridcolor='rgba(0,0,0,0.1)'
#         ),
#         yaxis=dict(
#             title='Axial Position S (mm)',
#             autorange='reversed',  # 0 at top
#             showgrid=True,
#             gridcolor='rgba(0,0,0,0.1)'
#         ),
#         height=max(600, min(900, num_axial * 3)),  # Scale height with data
#         margin=dict(l=80, r=100, t=100, b=80),
#         plot_bgcolor='rgb(240,240,240)'  # Light gray background for blank cells
#     )
    
#     # Config for better zoom
#     config = {
#         'scrollZoom': True,
#         'displayModeBar': True,
#     }
    
#     # Output path
#     if output_path is None:
#         temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
#         temp_dir.mkdir(exist_ok=True)
#         output_path = str(temp_dir / f'heatmap_{id(grid_data)}.html')
    
#     fig.write_html(output_path, include_plotlyjs='cdn', config=config)
    
#     return output_path


# def create_plotly_3d_pipe_html(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     inner_radius_mm: float = 100.0,
#     output_path: Optional[str] = None,
#     c_spacing_deg: float = None,
#     s_spacing_mm: float = None,
# ) -> str:
#     """
#     Create interactive 3D pipe using Plotly Surface.
#     Optimized for large datasets (200k+ cells).
    
#     Args:
#         grid_data: 2D list of thickness values [axial][circumferential]
#         nominal_mm: Nominal wall thickness
#         inner_radius_mm: Inner radius of pipe
#         output_path: Path to save HTML file
#         c_spacing_deg: Circumferential spacing per cell in degrees
#         s_spacing_mm: Axial spacing per cell in mm
        
#     Returns:
#         Path to generated HTML file
#     """
#     import plotly.graph_objects as go
    
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     if c_spacing_deg is None:
#         c_spacing_deg = 360.0 / num_circum
#     if s_spacing_mm is None:
#         s_spacing_mm = 5.0
    
#     # Create coordinate arrays
#     theta = np.linspace(0, 2 * np.pi, num_circum + 1)  # +1 to close circle
#     z_positions = np.array([i * s_spacing_mm for i in range(num_axial)])
    
#     theta_grid, z_grid = np.meshgrid(theta, z_positions)
    
#     outer_radius = inner_radius_mm + nominal_mm
    
#     x = outer_radius * np.cos(theta_grid)
#     y = outer_radius * np.sin(theta_grid)
#     z = z_grid
    
#     # Build thickness array for surface coloring
#     thickness_array = np.full((num_axial, num_circum + 1), np.nan)
#     for i in range(num_axial):
#         for j in range(num_circum):
#             val = grid_data[i][j]
#             if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
#                 thickness_array[i, j] = val
#         thickness_array[i, num_circum] = thickness_array[i, 0]  # Close circle
    
#     # Create custom hover text
#     customdata = np.empty((num_axial, num_circum + 1), dtype=object)
#     for i in range(num_axial):
#         for j in range(num_circum + 1):
#             jj = j % num_circum
#             c_pos = c_spacing_deg * jj
#             s_pos = i * s_spacing_mm
#             val = thickness_array[i, j]
#             if np.isnan(val):
#                 customdata[i, j] = f"C: {c_pos:.1f} deg | S: {s_pos:.1f} mm | BLANK"
#             else:
#                 pct = (val / nominal_mm) * 100
#                 customdata[i, j] = f"C: {c_pos:.1f} deg | S: {s_pos:.1f} mm | {val:.3f} mm ({pct:.1f}%)"
    
#     fig = go.Figure()
    
#     # Single optimized surface trace
#     fig.add_trace(go.Surface(
#         x=x,
#         y=y,
#         z=z,
#         surfacecolor=thickness_array,
#         colorscale=[
#             [0.0, 'rgb(139,0,0)'],
#             [0.2, 'rgb(255,69,0)'],
#             [0.4, 'rgb(255,215,0)'],
#             [0.6, 'rgb(154,205,50)'],
#             [0.8, 'rgb(34,139,34)'],
#             [1.0, 'rgb(0,100,0)'],
#         ],
#         cmin=nominal_mm * 0.6,
#         cmax=nominal_mm * 1.1,
#         colorbar=dict(
#             title=dict(text='Thickness (mm)', side='right'),
#             tickvals=[nominal_mm * p for p in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]],
#             ticktext=[f'{nominal_mm*p:.2f} ({p*100:.0f}%)' for p in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1]],
#             len=0.75,
#             thickness=20,
#         ),
#         customdata=customdata,
#         hovertemplate='%{customdata}<extra></extra>',
#         lighting=dict(ambient=0.7, diffuse=0.8, specular=0.2, roughness=0.5),
#         lightposition=dict(x=0, y=0, z=10000),
#         opacity=1.0,
#         showscale=True,
#     ))
    
#     # Layout optimized for performance
#     fig.update_layout(
#         title=dict(
#             text=f'3D Pipe Wall Thickness<br>'
#                  f'<span style="font-size:12px">Grid: {num_axial} x {num_circum} | '
#                  f'C: {c_spacing_deg:.2f} deg | S: {s_spacing_mm:.1f} mm | '
#                  f'Nominal: {nominal_mm:.2f} mm</span>',
#             x=0.5,
#             font=dict(size=16)
#         ),
#         scene=dict(
#             xaxis=dict(title='X (mm)', showgrid=True, gridwidth=1),
#             yaxis=dict(title='Y (mm)', showgrid=True, gridwidth=1),
#             zaxis=dict(title='Axial S (mm)', showgrid=True, gridwidth=1),
#             aspectmode='data',
#             camera=dict(
#                 eye=dict(x=1.5, y=1.5, z=0.8),
#                 projection=dict(type='perspective')
#             ),
#         ),
#         height=850,
#         margin=dict(l=0, r=50, t=80, b=0),
#         uirevision='constant',
#     )
    
#     # Config for interactivity
#     config = {
#         'scrollZoom': True,
#         'displayModeBar': True,
#         'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
#         'displaylogo': False,
#     }
    
#     if output_path is None:
#         temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
#         temp_dir.mkdir(exist_ok=True)
#         output_path = str(temp_dir / f'pipe_3d_{id(grid_data)}.html')
    
#     # Write with minimal overhead
#     fig.write_html(
#         output_path, 
#         include_plotlyjs='cdn',
#         config=config,
#         full_html=True,
#         include_mathjax=False,
#     )
    
#     return output_path


# def create_pyvista_3d_pipe_html(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     inner_radius_mm: float = 100.0,
#     output_path: Optional[str] = None,
#     c_spacing_deg: float = None,
#     s_spacing_mm: float = None,
# ) -> str:
#     """
#     Create interactive 3D pipe using PyVista for full grid visualization.
#     Handles large datasets (200k+ cells) with discrete cell coloring.
#     Must be opened in new tab (not iframe) due to CSP restrictions.
    
#     Args:
#         grid_data: 2D list of thickness values [axial][circumferential]
#         nominal_mm: Nominal wall thickness
#         inner_radius_mm: Inner radius of pipe
#         output_path: Path to save HTML file
#         c_spacing_deg: Circumferential spacing per cell in degrees
#         s_spacing_mm: Axial spacing per cell in mm
        
#     Returns:
#         Path to generated HTML file
#     """
#     try:
#         import pyvista as pv
#     except ImportError:
#         raise ImportError("PyVista required. Install: pip install 'pyvista[jupyter]'")
    
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     if c_spacing_deg is None:
#         c_spacing_deg = 360.0 / num_circum
#     if s_spacing_mm is None:
#         s_spacing_mm = 5.0
    
#     # Create coordinate arrays for cell corners
#     theta = np.linspace(0, 2 * np.pi, num_circum + 1)
#     z_positions = np.array([i * s_spacing_mm for i in range(num_axial + 1)])
    
#     theta_grid, z_grid = np.meshgrid(theta, z_positions)
    
#     outer_radius = inner_radius_mm + nominal_mm
    
#     x = outer_radius * np.cos(theta_grid)
#     y = outer_radius * np.sin(theta_grid)
#     z = z_grid
    
#     # Create structured grid
#     grid = pv.StructuredGrid(x, y, z)
    
#     # Cell data for thickness (one value per cell)
#     thickness_values = np.zeros(num_axial * num_circum)
#     for i in range(num_axial):
#         for j in range(num_circum):
#             idx = i * num_circum + j
#             val = grid_data[i][j]
#             if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
#                 thickness_values[idx] = np.nan
#             else:
#                 thickness_values[idx] = val
    
#     grid.cell_data['Thickness (mm)'] = thickness_values
    
#     # Create plotter
#     pv.global_theme.background = 'white'
#     plotter = pv.Plotter(off_screen=True, window_size=[1600, 1000])
    
#     plotter.add_mesh(
#         grid,
#         scalars='Thickness (mm)',
#         cmap='RdYlGn',
#         clim=[nominal_mm * 0.6, nominal_mm * 1.1],
#         show_edges=True,
#         edge_color='gray',
#         line_width=0.5,
#         nan_color='lightgray',
#         nan_opacity=0.3,
#         lighting=True,
#         smooth_shading=False,  # Flat shading for discrete cells
#         scalar_bar_args={
#             'title': f'Thickness (mm)',
#             'title_font_size': 14,
#             'label_font_size': 12,
#             'n_labels': 6,
#             'fmt': '%.2f',
#             'vertical': True,
#         }
#     )
    
#     plotter.add_axes(xlabel='X (mm)', ylabel='Y (mm)', zlabel='Axial (mm)')
    
#     total_length = num_axial * s_spacing_mm
#     plotter.camera_position = [
#         (outer_radius * 3, -outer_radius * 3, total_length * 0.5),
#         (0, 0, total_length * 0.5),
#         (0, 0, 1)
#     ]
    
#     plotter.add_title(
#         f'3D Pipe Wall Thickness | Grid: {num_axial} x {num_circum} | '
#         f'C: {c_spacing_deg:.2f} deg | S: {s_spacing_mm:.1f} mm | Nominal: {nominal_mm:.2f} mm',
#         font_size=10
#     )
    
#     if output_path is None:
#         temp_dir = Path(tempfile.gettempdir()) / 'pipe_viz'
#         temp_dir.mkdir(exist_ok=True)
#         output_path = str(temp_dir / f'pipe_pyvista_{id(grid_data)}.html')
    
#     # Export to interactive HTML (requires trame)
#     plotter.export_html(output_path)
#     plotter.close()
    
#     return output_path


# def generate_thickness_report(
#     grid_data: List[List[float]], 
#     nominal_mm: float,
#     inner_radius_mm: float = 100.0
# ) -> dict:
#     """
#     Generate summary statistics for the thickness data.
    
#     Returns:
#         Dictionary with statistics and critical areas
#     """
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     # Flatten valid values
#     valid_values = []
#     critical_locations = []  # (axial, circum, thickness, pct)
    
#     for i in range(num_axial):
#         for j in range(num_circum):
#             val = grid_data[i][j]
#             if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
#                 valid_values.append(val)
#                 pct = (val / nominal_mm) * 100
#                 if pct < 80:  # Below 80% is concerning
#                     critical_locations.append({
#                         'axial_idx': i,
#                         'circum_idx': j,
#                         'axial_mm': i * 5.0,
#                         'circum_deg': (j / num_circum) * 360,
#                         'thickness_mm': val,
#                         'pct_nominal': pct
#                     })
    
#     if not valid_values:
#         return {'error': 'No valid thickness values found'}
    
#     values = np.array(valid_values)
    
#     # Sort critical locations by severity
#     critical_locations.sort(key=lambda x: x['pct_nominal'])
    
#     return {
#         'grid_size': {'axial': num_axial, 'circumferential': num_circum},
#         'total_points': num_axial * num_circum,
#         'valid_points': len(valid_values),
#         'nominal_mm': nominal_mm,
#         'inner_radius_mm': inner_radius_mm,
#         'statistics': {
#             'min': float(np.min(values)),
#             'max': float(np.max(values)),
#             'mean': float(np.mean(values)),
#             'std': float(np.std(values)),
#             'median': float(np.median(values)),
#             'min_pct': float((np.min(values) / nominal_mm) * 100),
#             'max_pct': float((np.max(values) / nominal_mm) * 100),
#             'mean_pct': float((np.mean(values) / nominal_mm) * 100),
#         },
#         'critical_areas': critical_locations[:20],  # Top 20 worst spots
#         'severity_counts': {
#             'critical_below_70': sum(1 for v in values if (v / nominal_mm) * 100 < 70),
#             'warning_70_80': sum(1 for v in values if 70 <= (v / nominal_mm) * 100 < 80),
#             'caution_80_90': sum(1 for v in values if 80 <= (v / nominal_mm) * 100 < 90),
#             'acceptable_90_100': sum(1 for v in values if 90 <= (v / nominal_mm) * 100 < 100),
#             'nominal_100_110': sum(1 for v in values if 100 <= (v / nominal_mm) * 100 < 110),
#             'above_110': sum(1 for v in values if (v / nominal_mm) * 100 >= 110),
#         }
#     }


























