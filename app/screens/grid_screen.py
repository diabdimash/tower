# app/screens/grid_screen.py
from typing import Optional
import pandas as pd
import json
from nicegui import ui, events, context
from datetime import datetime
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
import numpy as np
import asyncio

from ..screens import screen
from ..models.bands import DEFAULT_BANDS, Band
from ..components.grids.ut_grid import build_grid
from ..components.nav import nav_header
from ..components.command_palette import install_command_palette
from ..utils.grid_parser import _split_numeric_and_row_labels_simple
from engine.corrosion.cleanliness import DEFAULT_UPPER_READING_LIMIT, calculate_cleanliness, reading_limits


def get_color_for_value(value: float, nominal_mm: float = None) -> str:
    """Get hex color for a value based on percentage of nominal."""
    if value is None or not isinstance(value, (int, float)):
        return None
    
    # If no nominal provided, use bands from DEFAULT_BANDS
    if nominal_mm is None:
        for band in DEFAULT_BANDS:
            if band['min'] <= value < band['max']:
                return band['color'].lstrip('#')
        return None
    
    # Calculate percentage
    pct = (value / nominal_mm) * 100
    
    # Color bands based on percentage - matching DEFAULT_BANDS colors
    if pct < 60:
        return 'EF4444'  # Red - Critical
    elif pct < 82:
        return 'F97316'  # Orange - Warning
    elif pct < 88:
        return 'FBBF24'  # Amber - Caution
    elif pct < 94:
        return 'FDE047'  # Yellow - Marginal
    elif pct < 99.5:
        return '84CC16'  # Lime - Acceptable
    elif pct <= 105:
        return '22C55E'  # Green - Good
    else:
        return '10B981'  # Emerald - Excellent

def export_grid_to_excel(ctx, dataset_id: str, filename: str, 
                         is_filtered: bool = False, 
                         filter_min_mm: float = None,
                         nominal_mm: float = None) -> bytes:
    """Export grid to Excel with original format and color coding."""
    from io import BytesIO
    
    dataset = ctx.datasets.get(dataset_id)
    df = dataset.df.copy()
    source_filename = dataset.source_filename or filename
    
    if is_filtered and filter_min_mm:
        numeric_cols = df.columns[1:]
        for col in numeric_cols:
            mask = df[col] < filter_min_mm
            df.loc[mask, col] = None
    
    is_csv_format = source_filename.lower().endswith('.csv')
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Grid Data"
    
    if is_csv_format:
        _export_csv_format(ws, df, nominal_mm)
    else:
        _export_excel_format(ws, df, nominal_mm)
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output.getvalue()

def _export_csv_format(ws, df, nominal_mm):
    """Export in CSV format (data at row 8)."""
    ws['A1'] = 'Grid Data Export'
    ws['A2'] = f'Exported: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    ws['A3'] = f'Grid Size: {df.shape[0]} x {df.shape[1]-1}'
    if nominal_mm:
        ws['A4'] = f'Nominal Thickness: {nominal_mm:.3f} mm'
    
    for col_idx, header in enumerate(df.columns):
        cell = ws.cell(7, col_idx + 1)
        cell.value = str(header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    for row_idx, (_, row) in enumerate(df.iterrows()):
        excel_row = 8 + row_idx
        
        for col_idx, value in enumerate(row):
            cell = ws.cell(excel_row, col_idx + 1)
            
            if col_idx == 0:
                cell.value = str(value)
                cell.alignment = Alignment(horizontal='left')
            else:
                if pd.notna(value):
                    cell.value = float(value)
                    cell.number_format = '0.000'
                    
                    color = get_color_for_value(float(value), nominal_mm)
                    if color:
                        cell.fill = PatternFill(start_color=color, 
                                              end_color=color, 
                                              fill_type='solid')
                else:
                    cell.value = None
    
    for col in range(1, df.shape[1] + 1):
        ws.column_dimensions[get_column_letter(col)].width = 12

def _export_excel_format(ws, df, nominal_mm):
    """Export in Excel format (transposed, data at row 23)."""
    ws['A1'] = 'Grid Data Export'
    ws['B1'] = f'{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    
    if nominal_mm:
        ws['A2'] = 'Nominal Thickness (mm):'
        ws['B2'] = nominal_mm
    
    ws['A3'] = 'Grid Size:'
    ws['B3'] = f'{df.shape[0]} x {df.shape[1]-1}'
    
    row_labels = df.iloc[:, 0].tolist()
    col_headers = df.columns[1:].tolist()
    grid_data = df.iloc[:, 1:].values
    
    grid_transposed = grid_data.T
    
    ws.cell(22, 4, 'Position')
    ws.cell(22, 4).font = Font(bold=True)
    
    for col_idx, label in enumerate(row_labels):
        cell = ws.cell(22, 5 + col_idx)
        cell.value = str(label)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    for row_idx, header in enumerate(col_headers):
        cell = ws.cell(23 + row_idx, 4)
        cell.value = str(header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='left')
    
    for row_idx in range(grid_transposed.shape[0]):
        for col_idx in range(grid_transposed.shape[1]):
            cell = ws.cell(23 + row_idx, 5 + col_idx)
            value = grid_transposed[row_idx, col_idx]
            
            if pd.notna(value):
                cell.value = float(value)
                cell.number_format = '0.000'
                
                color = get_color_for_value(float(value), nominal_mm)
                if color:
                    cell.fill = PatternFill(start_color=color, 
                                          end_color=color, 
                                          fill_type='solid')
            else:
                cell.value = None
    
    for col in range(4, 5 + len(row_labels)):
        ws.column_dimensions[get_column_letter(col)].width = 10

def _run_3d_viewer(grid_data, nominal_mm, inner_radius_mm, source_filename):
    """Runs in a completely separate process - no GIL sharing with NiceGUI."""
    import sys
    import numpy as np
    import pyvista as pv
    from pyvista.plotting.opts import ElementType
    from pyvistaqt import BackgroundPlotter
    from PyQt5.QtWidgets import (
        QApplication, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QFrame, QProgressBar
    )
    from PyQt5.QtCore import Qt

    try:
        from vtkmodules.vtkRenderingFreeType import vtkBillboardTextActor3D
    except ImportError:
        try:
            from vtkmodules.vtkRenderingCore import vtkBillboardTextActor3D
        except ImportError:
            import vtk
            vtkBillboardTextActor3D = vtk.vtkBillboardTextActor3D

    pv.global_theme.allow_empty_mesh = True

    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    if num_axial == 0 or num_circum == 0:
        return

    axial_spacing = 5.0
    total_length = num_axial * axial_spacing
    outer_radius = inner_radius_mm + nominal_mm
    d_theta = 2 * np.pi / num_circum
    d_z = axial_spacing

    # Build mesh
    points = []
    faces = []
    scalars = []
    cell_metadata = []
    point_idx = 0

    for i in range(num_axial):
        for j in range(num_circum):
            val = grid_data[i][j]
            if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
                continue

            z0, z1 = i * d_z, (i + 1) * d_z
            theta0, theta1 = j * d_theta, (j + 1) * d_theta
            r_in, r_out = inner_radius_mm, inner_radius_mm + val

            p0 = [z0, r_in * np.cos(theta0), r_in * np.sin(theta0)]
            p1 = [z0, r_in * np.cos(theta1), r_in * np.sin(theta1)]
            p2 = [z1, r_in * np.cos(theta1), r_in * np.sin(theta1)]
            p3 = [z1, r_in * np.cos(theta0), r_in * np.sin(theta0)]
            p4 = [z0, r_out * np.cos(theta0), r_out * np.sin(theta0)]
            p5 = [z0, r_out * np.cos(theta1), r_out * np.sin(theta1)]
            p6 = [z1, r_out * np.cos(theta1), r_out * np.sin(theta1)]
            p7 = [z1, r_out * np.cos(theta0), r_out * np.sin(theta0)]

            points.extend([p0, p1, p2, p3, p4, p5, p6, p7])
            base = point_idx
            theta_mid = (theta0 + theta1) / 2

            for face in [
                [4, base+4, base+5, base+6, base+7],
                [4, base+3, base+2, base+1, base+0],
                [4, base+0, base+1, base+5, base+4],
                [4, base+2, base+3, base+7, base+6],
                [4, base+0, base+4, base+7, base+3],
                [4, base+1, base+2, base+6, base+5],
            ]:
                faces.append(face)
                scalars.append(val)
                cell_metadata.append((i+1, j+1, z0, np.degrees(theta0), theta_mid))

            point_idx += 8

    if not points:
        return

    points = np.array(points)
    faces = np.array([item for face in faces for item in face])
    scalars = np.array(scalars)

    mesh = pv.PolyData(points, faces)
    mesh.cell_data['Wall Thickness (mm)'] = scalars
    mesh.cell_data['% of Nominal'] = (scalars / nominal_mm) * 100
    mesh.cell_data['Row'] = np.array([m[0] for m in cell_metadata])
    mesh.cell_data['Col'] = np.array([m[1] for m in cell_metadata])
    mesh.cell_data['Axial Position (mm)'] = np.array([m[2] for m in cell_metadata])
    mesh.cell_data['Circumferential Angle (deg)'] = np.array([m[3] for m in cell_metadata])
    mesh.cell_data['Theta Mid'] = np.array([m[4] for m in cell_metadata])

    # Qt app
    app = QApplication.instance() or QApplication(sys.argv)

    # Main window
    main_widget = QWidget()
    main_widget.setWindowTitle(f'Pipe Wall Thickness - {source_filename}')
    main_widget.resize(1700, 950)
    main_widget.setStyleSheet('background: #0f172a;')
    main_widget.setStyleSheet('''
        QWidget { background: #0f172a; }
        QMenuBar {
            background: #1e293b;
            color: #e2e8f0;
            font-family: "Segoe UI";
            font-size: 12px;
            padding: 2px;
            border-bottom: 1px solid #334155;
        }
        QMenuBar::item:selected { background: #334155; border-radius: 4px; }
        QMenu { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; }
        QMenu::item:selected { background: #334155; }
        QToolBar {
            background: #1e293b;
            border-bottom: 1px solid #334155;
            spacing: 4px;
            padding: 2px 6px;
        }
        QToolButton {
            background: transparent;
            color: #e2e8f0;
            border: none;
            border-radius: 4px;
            padding: 4px 8px;
            font-size: 11px;
        }
        QToolButton:hover { background: #334155; }
        QToolButton:pressed { background: #475569; }
        QSlider::groove:horizontal {
            background: #334155;
            height: 4px;
            border-radius: 2px;
        }
        QSlider::handle:horizontal {
            background: #60a5fa;
            width: 12px;
            height: 12px;
            border-radius: 6px;
            margin: -4px 0;
        }
        QSpinBox, QDoubleSpinBox, QLineEdit {
            background: #1e293b;
            color: #e2e8f0;
            border: 1px solid #334155;
            border-radius: 4px;
            padding: 2px 6px;
        }
        QLabel { background: transparent; color: #e2e8f0; }
    ''')

    root_layout = QHBoxLayout(main_widget)
    root_layout.setContentsMargins(0, 0, 0, 0)
    root_layout.setSpacing(0)

    # PyVista plotter embedded in Qt
    plotter = BackgroundPlotter(show=False, app=app)
    plotter.set_background('white')
    root_layout.addWidget(plotter.app_window, stretch=5)

    try:
        for menu_action in plotter.main_menu.actions():
            menu = menu_action.menu()
            if menu:
                for action in menu.actions():
                    if 'editor' in action.text().lower():
                        action.setVisible(False)
    except Exception:
        pass

    # Right sidebar
    sidebar = QWidget()
    sidebar.setFixedWidth(300)
    sidebar.setStyleSheet('''
        QWidget {
            background: #1e293b;
            color: #e2e8f0;
            font-family: "Segoe UI", sans-serif;
        }
        QLabel { background: transparent; }
    ''')
    sidebar_layout = QVBoxLayout(sidebar)
    sidebar_layout.setContentsMargins(16, 20, 16, 20)
    sidebar_layout.setSpacing(14)
    root_layout.addWidget(sidebar)

    # -- Helpers ------------------------------------------
    def divider():
        d = QFrame()
        d.setFrameShape(QFrame.HLine)
        d.setStyleSheet('color: #334155; margin: 2px 0;')
        return d

    def section_card(title, parent_layout):
        card = QWidget()
        card.setStyleSheet('''
            QWidget {
                background: #0f172a;
                border-radius: 10px;
            }
        ''')
        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(8)
        t = QLabel(title.upper())
        t.setStyleSheet('font-size: 9px; font-weight: 700; color: #475569; letter-spacing: 1.5px;')
        cl.addWidget(t)
        parent_layout.addWidget(card)
        return cl

    def value_row(label, parent_layout):
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setStyleSheet('font-size: 11px; color: #64748b;')
        val = QLabel('-')
        val.setStyleSheet('font-size: 11px; font-weight: 600; color: #cbd5e1;')
        val.setAlignment(Qt.AlignRight)
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(val)
        parent_layout.addLayout(row)
        return val

    def color_for_pct(pct):
        if pct < 75:   return '#ef4444'
        if pct < 82:   return '#f97316'
        if pct < 88:   return '#fbbf24'
        if pct < 94:   return '#9acd32'
        return '#22c55e'

    def styled_bar(color='#475569'):
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setTextVisible(False)
        bar.setFixedHeight(6)
        bar.setStyleSheet(f'''
            QProgressBar {{ background: #1e293b; border-radius: 3px; border: none; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 3px; }}
        ''')
        return bar

    # -- Header -------------------------------------------
    title_lbl = QLabel(f'🔩 {source_filename}')
    title_lbl.setStyleSheet('font-size: 13px; font-weight: 700; color: #94a3b8;')
    title_lbl.setWordWrap(True)
    sidebar_layout.addWidget(title_lbl)
    sidebar_layout.addWidget(divider())

    # -- Grid Info card ------------------------------------
    gi = section_card('Grid Info', sidebar_layout)

    size_lbl = QLabel(f'{num_axial} × {num_circum}')
    size_lbl.setStyleSheet('font-size: 26px; font-weight: 800; color: #f1f5f9;')
    gi.addWidget(size_lbl)

    cells_lbl = QLabel(f'{num_axial * num_circum:,} total cells')
    cells_lbl.setStyleSheet('font-size: 11px; color: #64748b;')
    gi.addWidget(cells_lbl)

    nom_lbl = QLabel(f'Nominal: {nominal_mm:.3f} mm')
    nom_lbl.setStyleSheet('font-size: 12px; color: #94a3b8; margin-top: 2px;')
    gi.addWidget(nom_lbl)

    # -- Statistics card ------------------------------------
    st = section_card('Statistics', sidebar_layout)

    min_val = float(scalars.min())
    max_val = float(scalars.max())
    avg_val = float(scalars.mean())
    min_pct_val = (min_val / nominal_mm) * 100
    min_color = color_for_pct(min_pct_val)

    min_big = QLabel(f'{min_val:.3f} mm')
    min_big.setStyleSheet(f'font-size: 22px; font-weight: 800; color: {min_color};')
    st.addWidget(min_big)

    min_sub = QLabel(f'Minimum  -  {min_pct_val:.1f}% of nominal')
    min_sub.setStyleSheet(f'font-size: 11px; color: {min_color}; opacity: 0.8;')
    st.addWidget(min_sub)

    min_bar = styled_bar(min_color)
    min_bar.setFixedHeight(8)
    min_bar.setValue(int(min_pct_val))
    min_bar.setStyleSheet(f'''
        QProgressBar {{ background: #1e293b; border-radius: 4px; border: none; }}
        QProgressBar::chunk {{ background: {min_color}; border-radius: 4px; }}
    ''')
    st.addWidget(min_bar)

    st.addWidget(divider())

    max_row_val = value_row('Maximum', st)
    max_row_val.setText(f'{max_val:.3f} mm  ({(max_val/nominal_mm)*100:.1f}%)')

    avg_row_val = value_row('Average', st)
    avg_row_val.setText(f'{avg_val:.3f} mm  ({(avg_val/nominal_mm)*100:.1f}%)')

    sidebar_layout.addWidget(divider())

    # -- Selected Cell card --------------------------------
    sc = section_card('Selected Cell', sidebar_layout)

    sel_hint = QLabel('Right-click a cell to inspect')
    sel_hint.setStyleSheet('font-size: 11px; color: #475569; font-style: italic;')
    sc.addWidget(sel_hint)

    sel_pos = QLabel('')
    sel_pos.setStyleSheet('font-size: 15px; font-weight: 700; color: #f1f5f9;')
    sel_pos.setVisible(False)
    sc.addWidget(sel_pos)

    sel_thick = QLabel('')
    sel_thick.setStyleSheet('font-size: 13px; font-weight: 600; color: #22c55e;')
    sel_thick.setVisible(False)
    sc.addWidget(sel_thick)

    sel_bar = styled_bar()
    sel_bar.setFixedHeight(10)
    sel_bar.setVisible(False)
    sc.addWidget(sel_bar)

    sel_status_lbl = QLabel('')
    sel_status_lbl.setStyleSheet('font-size: 12px; font-weight: 700;')
    sel_status_lbl.setVisible(False)
    sc.addWidget(sel_status_lbl)

    sc.addWidget(divider())

    sel_axial = value_row('Axial position', sc)
    sel_angle = value_row('Circumferential', sc)
    sel_loss = value_row('Wall loss', sc)
    sel_loss_pct = value_row('Loss %', sc)

    sidebar_layout.addStretch()

    # Legend card
    leg = section_card('Color Legend', sidebar_layout)
    legend_items = [
        ('#ef4444', '< 75%   Critical'),
        ('#f97316', '75-82%  Warning'),
        ('#fbbf24', '82-88%  Caution'),
        ('#9acd32', '88-94%  Marginal'),
        ('#22c55e', '≥ 94%   Good'),
    ]
    for color, label in legend_items:
        row = QHBoxLayout()
        dot = QLabel('●')
        dot.setStyleSheet(f'color: {color}; font-size: 14px;')
        dot.setFixedWidth(20)
        lbl = QLabel(label)
        lbl.setStyleSheet('font-size: 11px; color: #94a3b8; font-family: monospace;')
        row.addWidget(dot)
        row.addWidget(lbl)
        row.addStretch()
        leg.addLayout(row)


    # -- PyVista mesh --------------------------------------
    plotter.add_mesh(
        mesh,
        scalars='Wall Thickness (mm)',
        cmap='RdYlGn',
        clim=[nominal_mm * 0.6, nominal_mm * 1.1],
        show_edges=True,
        edge_color='black',
        line_width=0.5,
        opacity=1.0,
        lighting=True,
        pickable=True,
        scalar_bar_args={
            'title': 'Thickness (mm)\n',
            'title_font_size': 14,
            'label_font_size': 12,
            'shadow': True,
            'n_labels': 6,
            'fmt': '%.2f',
            'vertical': True,
            'position_x': 0.88,
            'position_y': 0.25,
            'width': 0.07,
            'height': 0.55,
        }
    )

    plotter.add_camera_orientation_widget()
    plotter.camera_position = [
        (total_length * 1.5, -outer_radius * 3, outer_radius * 2),
        (total_length * 0.5, 0, 0),
        (0, 0, 1)
    ]
    

    # -- Indicators ----------------------------------------
    indicator_radius = outer_radius * 1.3
    n_arc_points = 36
    axial_drop = outer_radius * 1.6
    ring_r = outer_radius * 1.05
    n_ring_points = 64
    ring_angles = np.linspace(0, 2 * np.pi, n_ring_points, endpoint=True)
    tri_size = outer_radius * 0.12

    arc = pv.PolyData(np.zeros((n_arc_points, 3)))
    arc.lines = np.hstack([[n_arc_points], np.arange(n_arc_points)])
    arc_actor = plotter.add_mesh(arc, color='#60a5fa', line_width=3, pickable=False)
    arc_actor.SetVisibility(False)

    radial_line = pv.PolyData(np.array([[0,0,0],[0,indicator_radius,0]], dtype=float))
    radial_line.lines = np.array([2,0,1])
    line_actor = plotter.add_mesh(radial_line, color='#60a5fa', line_width=3, pickable=False)
    line_actor.SetVisibility(False)

    ref_line = pv.PolyData(np.array([[0,0,0],[0,indicator_radius,0]], dtype=float))
    ref_line.lines = np.array([2,0,1])
    ref_actor = plotter.add_mesh(ref_line, color='#475569', line_width=2, pickable=False)
    ref_actor.SetVisibility(False)

    radial_label = vtkBillboardTextActor3D()
    radial_label.SetInput("")
    radial_label.GetTextProperty().SetFontSize(18)
    radial_label.GetTextProperty().SetColor(0.376, 0.647, 0.98)
    radial_label.GetTextProperty().SetBold(True)
    radial_label.GetTextProperty().SetFontFamilyToCourier()
    radial_label.SetVisibility(False)
    plotter.renderer.AddActor(radial_label)

    ring_pts = np.column_stack([np.zeros(n_ring_points), ring_r*np.cos(ring_angles), ring_r*np.sin(ring_angles)])
    axial_ring = pv.PolyData(ring_pts)
    axial_ring.lines = np.hstack([[n_ring_points], np.arange(n_ring_points)])
    axial_ring_actor = plotter.add_mesh(axial_ring, color='#f87171', line_width=3, pickable=False)
    axial_ring_actor.SetVisibility(False)

    axial_drop_line = pv.PolyData(np.array([[0,0,-ring_r],[0,0,-axial_drop]], dtype=float))
    axial_drop_line.lines = np.array([2,0,1])
    axial_drop_actor = plotter.add_mesh(axial_drop_line, color='#f87171', line_width=2, pickable=False)
    axial_drop_actor.SetVisibility(False)

    axial_axis = pv.PolyData(np.array([[0,0,-axial_drop],[total_length,0,-axial_drop]], dtype=float))
    axial_axis.lines = np.array([2,0,1])
    axial_axis_actor = plotter.add_mesh(axial_axis, color='#475569', line_width=2, pickable=False)
    axial_axis_actor.SetVisibility(False)

    n_ticks = min(11, num_axial)
    tick_spacing = total_length / max(n_ticks - 1, 1)
    tick_height = outer_radius * 0.15
    tick_pts_list, tick_lines_list, pt_offset = [], [], 0
    for t in range(n_ticks):
        tz = t * tick_spacing
        tick_pts_list.extend([[tz,0,-axial_drop-tick_height],[tz,0,-axial_drop+tick_height]])
        tick_lines_list.extend([2, pt_offset, pt_offset+1])
        pt_offset += 2
    tick_mesh = pv.PolyData(np.array(tick_pts_list))
    tick_mesh.lines = np.array(tick_lines_list)
    tick_actor = plotter.add_mesh(tick_mesh, color='#475569', line_width=1, pickable=False)
    tick_actor.SetVisibility(False)

    axial_marker = pv.PolyData(
        np.array([[0,0,-axial_drop],[0-tri_size,0,-axial_drop-tri_size*1.5],[0+tri_size,0,-axial_drop-tri_size*1.5]], dtype=float),
        np.array([3,0,1,2])
    )
    axial_marker_actor = plotter.add_mesh(axial_marker, color='#f87171', pickable=False)
    axial_marker_actor.SetVisibility(False)

    axial_label = vtkBillboardTextActor3D()
    axial_label.SetInput("")
    axial_label.GetTextProperty().SetFontSize(16)
    axial_label.GetTextProperty().SetColor(0.969, 0.529, 0.439)
    axial_label.GetTextProperty().SetBold(True)
    axial_label.GetTextProperty().SetFontFamilyToCourier()
    axial_label.SetVisibility(False)
    plotter.renderer.AddActor(axial_label)

    highlight_mesh = pv.PolyData(np.zeros((8,3)), np.array([4,0,1,2,3,4,4,5,6,7]))
    highlight_actor = plotter.add_mesh(
        highlight_mesh, color='#fbbf24', line_width=4,
        style='wireframe', pickable=False
    )
    highlight_actor.SetVisibility(False)

    # -- Pick callback -------------------------------------
    def on_pick(picked):
        if picked is None or not hasattr(picked, 'n_points') or picked.n_points == 0:
            return
        if 'Row' not in getattr(picked, 'cell_data', {}):
            return
        if len(picked.cell_data['Row']) == 0:
            return

        try:
            row = int(picked.cell_data['Row'][0])
            col = int(picked.cell_data['Col'][0])
            thickness = float(picked.cell_data['Wall Thickness (mm)'][0])
            pct = float(picked.cell_data['% of Nominal'][0])
            axial_mm = float(picked.cell_data['Axial Position (mm)'][0])
            angle_deg = float(picked.cell_data['Circumferential Angle (deg)'][0])
            theta_m = float(picked.cell_data['Theta Mid'][0])
        except (IndexError, KeyError, TypeError, ValueError):
            return

        loss = nominal_mm - thickness
        loss_pct = (loss / nominal_mm) * 100
        c = color_for_pct(pct)

        if pct < 75:   status_text = '!  CRITICAL'
        elif pct < 82: status_text = '!  WARNING'
        elif pct < 88: status_text = '●  CAUTION'
        elif pct < 94: status_text = '●  MARGINAL'
        else:          status_text = 'OK  GOOD'

        # Update sidebar
        sel_hint.setVisible(False)
        sel_pos.setText(f'Row {row},  Col {col}')
        sel_pos.setVisible(True)
        sel_thick.setText(f'{thickness:.3f} mm  -  {pct:.1f}%')
        sel_thick.setStyleSheet(f'font-size: 13px; font-weight: 600; color: {c};')
        sel_thick.setVisible(True)
        sel_bar.setValue(int(min(pct, 100)))
        sel_bar.setStyleSheet(f'''
            QProgressBar {{ background: #0f172a; border-radius: 5px; border: none; }}
            QProgressBar::chunk {{ background: {c}; border-radius: 5px; }}
        ''')
        sel_bar.setVisible(True)
        sel_status_lbl.setText(status_text)
        sel_status_lbl.setStyleSheet(f'font-size: 12px; font-weight: 700; color: {c};')
        sel_status_lbl.setVisible(True)
        sel_axial.setText(f'{axial_mm:.1f} mm')
        sel_angle.setText(f'{angle_deg:.1f}°')
        sel_loss.setText(f'{loss:.3f} mm')
        sel_loss_pct.setText(f'{loss_pct:.1f}%')
        sel_loss_pct.setStyleSheet(f'font-size: 11px; font-weight: 600; color: {c};')

        # Highlight cell
        if picked.n_points >= 4:
            pts = np.array(picked.points)
            highlight_mesh.points = pts[:8] if len(pts) >= 8 else np.vstack([pts, pts])[:8]
            highlight_actor.SetVisibility(True)

        cell_z = axial_mm + d_z / 2
        arc_radius = indicator_radius * 0.9
        angles = np.linspace(0, theta_m, n_arc_points)

        arc.points = np.column_stack([
            np.full(n_arc_points, cell_z),
            arc_radius * np.cos(angles),
            arc_radius * np.sin(angles)
        ])
        arc_actor.SetVisibility(True)

        radial_line.points = np.array([
            [cell_z, 0, 0],
            [cell_z, indicator_radius*np.cos(theta_m), indicator_radius*np.sin(theta_m)]
        ])
        line_actor.SetVisibility(True)

        ref_line.points = np.array([[cell_z,0,0],[cell_z,indicator_radius,0]])
        ref_actor.SetVisibility(True)

        radial_label.SetInput(f' {angle_deg:.1f}° ')
        radial_label.SetPosition(
            cell_z,
            indicator_radius * 1.05 * np.cos(theta_m),
            indicator_radius * 1.05 * np.sin(theta_m)
        )
        radial_label.SetVisibility(True)

        axial_ring.points = np.column_stack([
            np.full(n_ring_points, cell_z),
            ring_r * np.cos(ring_angles),
            ring_r * np.sin(ring_angles)
        ])
        axial_ring_actor.SetVisibility(True)

        axial_drop_line.points = np.array([[cell_z,0,-ring_r],[cell_z,0,-axial_drop]])
        axial_drop_actor.SetVisibility(True)
        axial_axis_actor.SetVisibility(True)
        tick_actor.SetVisibility(True)

        axial_marker.points = np.array([
            [cell_z, 0, -axial_drop],
            [cell_z-tri_size, 0, -axial_drop-tri_size*1.5],
            [cell_z+tri_size, 0, -axial_drop-tri_size*1.5],
        ])
        axial_marker_actor.SetVisibility(True)

        axial_label.SetInput(f' {axial_mm:.1f} mm ')
        axial_label.SetPosition(cell_z, 0, -axial_drop - tri_size * 3.0)
        axial_label.SetVisibility(True)

    plotter.enable_element_picking(
        mode=ElementType.CELL,
        callback=on_pick,
        show=False,
        show_message=False,
    )

    main_widget.show()
    app.exec_()


@screen('/corrosion/lml/session/{session_id}/grid')
def grid_screen(ctx, session_id: str):
    """Grid editor for analysis session."""

    CONTAINER_CLASS = 'w-full mx-auto px-10 container-calc'
    
    # View mode state for cleanliness filtering
    view_state = {
        'mode': 'raw',  # 'raw', 'filtered', 'analysis'
        'original_dataset_id': None,
        'temp_dataset_id': None,
        'stats': None,  # CleanlinessStats
        'nominal_mm': None,
        'min_real_mm': None,
        'upper_limit_factor': DEFAULT_UPPER_READING_LIMIT,
    }

    # Get or create session
    session = ctx.session_service.get_session(session_id)
    if not session:
        ui.notify('Session not found', type='error')
        ui.navigate.to('/')
        return
    
    # Extract filtering parameters from session inputs
    if session.get('current_inputs'):
        limits = reading_limits(session['current_inputs'])
        view_state['nominal_mm'] = limits['nominal_mm']
        view_state['min_real_mm'] = limits['min_real_mm']
        view_state['upper_limit_factor'] = limits['upper_limit_factor']
    
    palette = install_command_palette()
    
    # Add styles
    ui.add_head_html("""
    <style>
    #   .sticky-toolbar { position: sticky; top: 56px; z-index: 15; }
    #   .sticky-toolbar .toolbar { background:#fff; padding:6px 10px; border-bottom:1px solid #e5e7eb; }
      .session-info-bar { 
        background: #f9fafb; 
        padding: 12px 24px; 
        border-bottom: 1px solid #e5e7eb; 
      }
      .upload-zone {
        border: 2px dashed #d1d5db;
        border-radius: 12px;
        background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
        transition: all 0.3s ease;
        min-height: 400px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .upload-zone:hover {
        border-color: #9ca3af;
        background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
      }
      .upload-content { text-align: center; padding: 48px; }
      .upload-icon { width: 80px; height: 80px; margin: 0 auto 24px; opacity: 0.5; }
      .file-types { display: inline-flex; gap: 12px; margin-top: 16px; }
      .file-type-badge {
        background: white;
        border: 1px solid #e5e7eb;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 12px;
        color: #6b7280;
        font-weight: 500;
      }
      
      /* Unified toolbar */
    #   .grid-toolbar {
    #     background: #ffffff;
    #     border-bottom: 1px solid #e5e7eb;
    #     padding: 12px 24px;
    #     display: flex;
    #     align-items: center;
    #     gap: 12px;
    #   }

      .grid-toolbar {
        background: transparent;
        padding: 2px 0px;
        display: flex;
        align-items: center;
        gap: 10px;
      }
                     
      .toolbar-section {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0 16px;
      }
      .toolbar-section:not(:last-child) {
        border-right: 1px solid #e5e7eb;
        padding-right: 24px;
      }
      .toolbar-section.no-border {
        border-right: none !important;
      }
      .toolbar-label {
        font-size: 12px;
        color: #6b7280;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
      }
      
      /* Session info - full width */
      .session-info {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        color: #374151;
      }
      .session-info .session-name {
        font-weight: 500;
        color: #1f2937;
      }
      .session-info .filename {
        color: #6b7280;
        font-size: 13px;
      }
      .session-info .grid-size {
        background: #f3f4f6;
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 12px;
        color: #6b7280;
        font-family: monospace;
      }
      
      /* Scale control with value indicator */
      .scale-control {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .scale-value {
        font-size: 13px;
        font-weight: 600;
        color: #374151;
        min-width: 40px;
        text-align: center;
        background: #f3f4f6;
        padding: 4px 8px;
        border-radius: 4px;
      }
      
      /* View mode toggle - NiceGUI blue active */
      .view-toggle {
        display: inline-flex;
        background: #f3f4f6;
        border-radius: 8px;
        padding: 3px;
        gap: 2px;
      }
      .view-toggle .q-btn {
        padding: 6px 12px !important;
        border-radius: 6px !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        color: #6b7280 !important;
        background: transparent !important;
        min-height: unset !important;
        min-width: 75px !important;
        text-transform: none !important;
        letter-spacing: 0.3px;
      }
      .view-toggle .q-btn:hover {
        color: #374151 !important;
        background: rgba(255,255,255,0.5) !important;
      }
      .view-toggle .q-btn.active,
      .view-toggle .view-toggle-btn.active {
        background: #5898d4 !important;
        color: white !important;
        box-shadow: 0 1px 3px rgba(88, 152, 212, 0.3);
      }
      .view-toggle .q-btn--disable {
        opacity: 0.35 !important;
      }
      
      /* Cleanliness badge */
      .cleanliness-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.15s ease;
      }
      .cleanliness-badge:hover { opacity: 0.85; }
      .cleanliness-badge.good { background: #dcfce7; color: #166534; }
      .cleanliness-badge.warning { background: #fef3c7; color: #92400e; }
      .cleanliness-badge.critical { background: #fee2e2; color: #991b1b; }
      
      /* Status chips */
      .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 500;
      }
      .status-chip.needs-calc { background: #fef3c7; color: #92400e; }
      .status-chip.calculated { background: #dcfce7; color: #166534; }
      .status-chip.no-results { background: #f3f4f6; color: #6b7280; }
      .status-chip.saving { background: #dbeafe; color: #1e40af; }
      .status-chip.saved { background: #f3f4f6; color: #6b7280; }
      
      /* Icon buttons */
      .icon-btn.q-btn {
        width: 36px !important;
        height: 36px !important;
        min-width: 36px !important;
        min-height: 36px !important;
        padding: 0 !important;
        border-radius: 8px !important;
        color: #6b7280 !important;
      }
      .icon-btn.q-btn:hover {
        background: #f3f4f6 !important;
        color: #374151 !important;
      }
      
      /* Action button - NiceGUI blue */
      .action-btn.q-btn {
        padding: 8px 16px !important;
        border-radius: 8px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        text-transform: none !important;
      }
      .action-btn.primary.q-btn {
        background: #5898d4 !important;
        color: white !important;
      }
      .action-btn.primary.q-btn:hover {
        background: #4a8bc7 !important;
      }
      
      /* Cleanliness popover */
      .cleanliness-popover { min-width: 280px; }
      .cleanliness-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 6px 0;
        border-bottom: 1px solid #f3f4f6;
      }
      .cleanliness-row:last-child { border-bottom: none; }
      .cleanliness-row.highlight {
        background: #f0fdf4;
        margin: 0 -12px;
        padding: 8px 12px;
        border-radius: 6px;
      }
      
      /* ===============================================================
         RESPONSIVE STYLES
         =============================================================== */
      
      /* 1920x1080 and below */
      @media (max-width: 1920px) {
        .grid-toolbar {
          padding: 10px 16px;
          gap: 8px;
        }
        .toolbar-section {
          gap: 8px;
          padding: 0 12px;
        }
        .toolbar-section:not(:last-child) {
          padding-right: 16px;
        }
        .session-info .session-name {
          max-width: 280px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .session-info .filename {
          max-width: 120px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .scale-control input[type="range"],
        .scale-control .q-slider {
          width: 100px !important;
        }
        .view-toggle .q-btn {
          min-width: 65px !important;
          padding: 5px 8px !important;
          font-size: 10px !important;
        }
        .action-btn.q-btn {
          padding: 6px 12px !important;
          font-size: 12px !important;
        }
        .icon-btn.q-btn {
          width: 32px !important;
          height: 32px !important;
          min-width: 32px !important;
          min-height: 32px !important;
        }
        .cleanliness-badge {
          padding: 5px 10px;
          font-size: 12px;
        }
        .status-chip {
          padding: 3px 8px;
          font-size: 11px;
        }
        .scale-value {
          font-size: 11px;
          min-width: 36px;
          padding: 3px 6px;
        }
      }
      
      /* 1600px and below - more compact */
      @media (max-width: 1600px) {
        .grid-toolbar {
          padding: 8px 12px;
          gap: 6px;
          flex-wrap: nowrap;
        }
        .toolbar-section {
          gap: 6px;
          padding: 0 8px;
        }
        .toolbar-section:not(:last-child) {
          padding-right: 12px;
        }
        .session-info {
          gap: 6px;
          font-size: 12px;
        }
        .session-info .session-name {
          max-width: 200px;
          font-size: 12px;
        }
        .session-info .filename {
          display: none; /* Hide filename on small screens */
        }
        .session-info .grid-size {
          font-size: 10px;
          padding: 2px 6px;
        }
        .scale-control input[type="range"],
        .scale-control .q-slider {
          width: 80px !important;
        }
        .view-toggle .q-btn {
          min-width: 55px !important;
          padding: 4px 6px !important;
          font-size: 9px !important;
        }
        .action-btn.q-btn {
          padding: 5px 10px !important;
          font-size: 11px !important;
        }
        .action-btn.q-btn .q-icon {
          font-size: 16px !important;
        }
        /* Hide "Calculations" text, show only icon */
        .action-btn.q-btn .q-btn__content > span:not(.q-icon) {
          display: none;
        }
        .icon-btn.q-btn {
          width: 28px !important;
          height: 28px !important;
          min-width: 28px !important;
          min-height: 28px !important;
        }
        .cleanliness-badge {
          padding: 4px 8px;
          font-size: 11px;
          gap: 4px;
        }
        .status-chip {
          padding: 2px 6px;
          font-size: 10px;
        }
        .scale-value {
          font-size: 10px;
          min-width: 32px;
          padding: 2px 4px;
        }
      }
      
      /* 1366px and below - minimal */
      @media (max-width: 1366px) {
        .grid-toolbar {
          padding: 6px 10px;
        }
        .toolbar-section {
          gap: 4px;
          padding: 0 6px;
        }
        .toolbar-section:not(:last-child) {
          padding-right: 8px;
        }
        .session-info .session-name {
          max-width: 150px;
          font-size: 11px;
        }
        .session-info .grid-size {
          display: none; /* Hide grid size */
        }
        .status-chip {
          display: none; /* Hide status chip on very small screens */
        }
        .scale-control input[type="range"],
        .scale-control .q-slider {
          width: 60px !important;
        }
        .view-toggle {
          padding: 2px;
        }
        .view-toggle .q-btn {
          min-width: 45px !important;
          padding: 3px 5px !important;
          font-size: 8px !important;
        }
        .cleanliness-badge {
          padding: 3px 6px;
          font-size: 10px;
        }
        /* Hide save status text */
        .status-chip.saved span:not(.q-icon) {
          display: none;
        }
      }
      
    </style>
    """)
    
    # Grid reference for toolbar
    grid_ref = {'grid': None, 'apply': None, 'flush': None}
    
    # References for cleanliness UI elements
    cleanliness_refs = {
        'badge': None,
        'badge_pct': None,
    }
    
    # Save status reference
    save_status_ref = {'label': None, 'icon': None}
    
    def get_cleanliness_color_class(pct):
        """Get CSS class based on cleanliness percentage."""
        if pct is None:
            return 'warning'
        if pct >= 80:
            return 'good'
        elif pct >= 50:
            return 'warning'
        else:
            return 'critical'
    
    def calculate_and_update_cleanliness(dataset_id: str):
        """Calculate cleanliness stats and update the badge."""
        try:
            dataset = ctx.datasets.get(dataset_id)
            if not dataset:
                return
            
            grid = dataset.df.iloc[:, 1:].values.tolist()
            
            stats = calculate_cleanliness(
                grid,
                nominal_mm=view_state['nominal_mm'],
                min_real_mm=view_state['min_real_mm'],
                upper_limit_factor=view_state['upper_limit_factor'],
            )
            view_state['stats'] = stats
            
            # Update badge
            update_cleanliness_badge(stats)
            
        except Exception as e:
            print(f"Error calculating cleanliness: {e}")
            import traceback
            traceback.print_exc()
    
    def update_cleanliness_badge(stats):
        """Update the cleanliness badge display."""
        if not cleanliness_refs['badge']:
            return
        
        # Get percentage based on current view mode
        # Mapping: raw -> partial (Layer 0+1), filtered -> base (Layer 0+1+2), analysis -> final (all)
        mode = view_state['mode']
        if mode == 'raw':
            pct = stats.partial_cleanliness_pct
        elif mode == 'filtered':
            pct = stats.base_cleanliness_pct
        else:  # analysis
            pct = stats.final_cleanliness_pct
        
        # Update badge styling
        color_class = get_cleanliness_color_class(pct)
        
        # Update badge classes
        badge = cleanliness_refs['badge']
        badge.classes(remove='good warning critical')
        badge.classes(add=color_class)
        
        # Update percentage text
        if cleanliness_refs['badge_pct']:
            cleanliness_refs['badge_pct'].set_text(f'{pct:.1f}%' if pct is not None else '--%')
    
    def show_cleanliness_popover():
        """Show detailed cleanliness breakdown popover."""
        stats = view_state['stats']
        if not stats:
            ui.notify('No cleanliness data available', type='warning')
            return
        
        mode = view_state['mode']
        total = stats.total_cells
        
        # Get current view percentage based on mode
        if mode == 'raw':
            pct = stats.partial_cleanliness_pct
            filtered_count = stats.original_empty + stats.negative_values
            valid_count = total - filtered_count
        elif mode == 'filtered':
            pct = stats.base_cleanliness_pct
            filtered_count = stats.original_empty + stats.negative_values + (stats.above_threshold if view_state['nominal_mm'] else 0)
            valid_count = total - filtered_count
        else:  # analysis
            pct = stats.final_cleanliness_pct
            filtered_count = stats.total_filtered
            valid_count = stats.valid_cells
        
        # Softer colors
        mode_colors = {'raw': '#10b981', 'filtered': '#f59e0b', 'analysis': '#8b5cf6'}
        mode_labels = {'raw': 'Raw Data', 'filtered': 'Filtered', 'analysis': 'Analysis'}
        
        with ui.dialog() as dialog:
            with ui.element('div').style(
                'width: 360px; border-radius: 8px; overflow: hidden; background: #fafafa; '
                'box-shadow: 0 20px 40px rgba(0,0,0,0.15);'
            ):
                # Header - truly full width
                with ui.element('div').style(f'background: {mode_colors[mode]}; padding: 20px 24px;'):
                    with ui.row().classes('items-center justify-between w-full'):
                        ui.label('Data Cleanliness').classes('text-sm font-medium').style('color: rgba(255,255,255,0.85);')
                        ui.button(icon='close', on_click=dialog.close).props('flat round dense size=sm').style('color: white; opacity: 0.7;')
                    
                    with ui.row().classes('items-baseline gap-2 mt-2'):
                        ui.label(f'{pct:.1f}').classes('text-5xl font-bold').style('color: white; line-height: 1;')
                        ui.label('%').classes('text-xl font-medium').style('color: rgba(255,255,255,0.8);')
                        ui.label(f'• {mode_labels[mode]}').classes('text-sm ml-2').style('color: rgba(255,255,255,0.7);')
                    
                    # Grid info
                    with ui.row().classes('items-center gap-2 mt-4 text-xs').style('color: rgba(255,255,255,0.75);'):
                        ui.icon('grid_on', size='14px')
                        ui.label(f'{total:,} cells')
                        if view_state['nominal_mm']:
                            ui.label('•')
                            ui.label(f'Nom: {view_state["nominal_mm"]:.2f}mm')
                        if view_state['min_real_mm']:
                            ui.label('•')
                            ui.label(f'Min: {view_state["min_real_mm"]:.2f}mm')
                
                # Content
                with ui.element('div').style('padding: 16px 24px 20px 24px;'):
                    
                    # Stat row helper - consistent structure
                    def stat_line(icon, color, label, count):
                        pct_val = (count / total * 100) if total > 0 else 0
                        with ui.row().classes('items-center w-full').style('padding: 12px 0; border-bottom: 1px solid #efefef;'):
                            ui.icon(icon, size='18px').style(f'color: {color}; width: 24px; flex-shrink: 0;')
                            ui.label(label).classes('text-sm text-gray-600 flex-1').style('margin-left: 12px;')
                            ui.label(f'{count:,}').classes('text-sm font-semibold text-gray-700').style('width: 75px; text-align: right;')
                            ui.label(f'{pct_val:.1f}%').classes('text-xs text-gray-400').style('width: 50px; text-align: right;')
                    
                    # Always show empty cells
                    stat_line('radio_button_unchecked', '#9ca3af', 'Empty Cells', stats.original_empty)
                    
                    # Show negative values (all modes)
                    stat_line('remove_circle', '#f87171', 'Negative Values', stats.negative_values)
                    
                    # Show above nominal only if nominal is set AND mode is filtered or analysis
                    if view_state['nominal_mm'] and mode in ('filtered', 'analysis'):
                        stat_line('north', '#a78bfa', f'Above >{view_state["nominal_mm"] * view_state["upper_limit_factor"]:.1f}mm', stats.above_threshold)
                    
                    # Show below min only if min_real is set AND mode is analysis
                    if view_state['min_real_mm'] and mode == 'analysis':
                        stat_line('south', '#fb923c', f'Below <{view_state["min_real_mm"]:.2f}mm', stats.below_min_real)
                    
                    # Total Filtered row
                    filtered_pct = (filtered_count / total * 100) if total > 0 else 0
                    with ui.row().classes('items-center w-full').style('padding: 12px 0; border-bottom: 1px solid #e0e0e0;'):
                        ui.icon('filter_alt', size='18px').style('color: #6b7280; width: 24px; flex-shrink: 0;')
                        ui.label('Total Filtered').classes('text-sm font-medium text-gray-700 flex-1').style('margin-left: 12px;')
                        ui.label(f'{filtered_count:,}').classes('text-sm font-semibold text-gray-700').style('width: 75px; text-align: right;')
                        ui.label(f'{filtered_pct:.1f}%').classes('text-xs text-gray-500').style('width: 50px; text-align: right;')
                    
                    # Valid cells row - using same structure
                    ui.element('div').style('height: 8px;')  # spacer
                    valid_pct = (valid_count / total * 100) if total > 0 else 0
                    with ui.element('div').style('background: #ecfdf5; border-radius: 6px; margin: 0 -8px;'):
                        with ui.row().classes('items-center w-full').style('padding: 12px 8px;'):
                            ui.icon('check_circle', size='18px').style('color: #10b981; width: 24px; flex-shrink: 0;')
                            ui.label('Valid Cells').classes('text-sm font-medium text-emerald-700 flex-1').style('margin-left: 12px;')
                            ui.label(f'{valid_count:,}').classes('text-sm font-semibold text-emerald-700').style('width: 75px; text-align: right;')
                            ui.label(f'{valid_pct:.1f}%').classes('text-xs text-emerald-500').style('width: 50px; text-align: right;')
        
        dialog.open()
    
    def handle_view_mode_change(new_mode: str):
        """Handle view mode toggle change."""
        if new_mode == view_state['mode']:
            return
        
        view_state['mode'] = new_mode
        
        # Update button states
        for mode in ['raw', 'filtered', 'analysis']:
            btn = cleanliness_refs.get(f'btn_{mode}')
            if btn:
                if mode == new_mode:
                    btn.classes(add='active')
                else:
                    btn.classes(remove='active')
        
        # Update cleanliness badge
        if view_state['stats']:
            update_cleanliness_badge(view_state['stats'])
        
        # Reload grid with new filtering
        if view_state['original_dataset_id']:
            load_and_display_dataset(view_state['original_dataset_id'])
    
    # Export dialog function (defined early for toolbar)


    def show_export_menu():
        with ui.dialog() as export_dialog, ui.card().classes('w-[600px]'):
            with ui.row().classes('w-full items-center justify-between mb-6'):
                with ui.row().classes('items-center gap-3'):
                    ui.icon('file_download', size='32px').classes('text-blue-600')
                    ui.label('Export Grid to Excel').classes('text-xl font-bold text-gray-800')
                ui.button(icon='close', on_click=export_dialog.close).props('flat round dense')
            
            nominal_mm = view_state['nominal_mm']
            
            # Loading state
            with ui.column().classes('w-full items-center justify-center py-12') as loading_el:
                loading_el.set_visibility(False)
                ui.spinner('dots', size='48px', color='primary')
                ui.label('Generating Excel file...').classes('text-gray-600 mt-4')
                ui.label('This may take a moment for large grids').classes('text-xs text-gray-400 mt-1')
            
            # Content
            with ui.column().classes('w-full gap-3 mb-6') as content_el:
                # Export Original
                with ui.card().props('flat').classes('w-full').style(
                    'border: 1px solid #e5e7eb; background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);'
                ):
                    with ui.row().classes('w-full items-center gap-4 p-4'):
                        with ui.element('div').classes('flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center').style(
                            'background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);'
                        ):
                            ui.icon('table_chart', size='24px').classes('text-white')
                        
                        with ui.column().classes('flex-1 gap-1'):
                            ui.label('Export Original Grid').classes('text-base font-semibold')
                            ui.label('Export unmodified grid with color coding').classes('text-sm text-gray-600')
                        
                        original_btn = ui.button('EXPORT', icon='download').props(
                            'unelevated'
                        ).classes('bg-blue-600 text-white px-6')
                
                # Export Filtered
                filtered_btn = None
                if view_state['min_real_mm']:
                    with ui.card().props('flat').classes('w-full').style(
                        'border: 1px solid #fdba74; background: linear-gradient(135deg, #fff7ed 0%, #ffffff 100%);'
                    ):
                        with ui.row().classes('w-full items-center gap-4 p-4'):
                            with ui.element('div').classes('flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center').style(
                                'background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);'
                            ):
                                ui.icon('filter_alt', size='24px').classes('text-white')
                            
                            with ui.column().classes('flex-1 gap-1'):
                                ui.label('Export Analysis Grid').classes('text-base font-semibold')
                                ui.label(f'Values below {view_state["min_real_mm"]:.3f}mm removed').classes('text-sm text-gray-600')
                            
                            filtered_btn = ui.button('EXPORT', icon='download').props(
                                'unelevated'
                            ).classes('bg-orange-600 text-white px-6')
        
        # Define handlers AFTER UI elements exist
        async def export_original(client):
            try:
                if not session.get('dataset_id'):
                    with client:
                        ui.notify('No dataset loaded', type='warning')
                    return
                
                with client:
                    content_el.set_visibility(False)
                    loading_el.set_visibility(True)
                
                dataset = ctx.datasets.get(session['dataset_id'])
                filename = f"{dataset.source_filename or 'grid'}_export.xlsx"
                
                excel_bytes = await asyncio.to_thread(
                    export_grid_to_excel,
                    ctx, session['dataset_id'], filename,
                    False, None, nominal_mm
                )
                
                with client:
                    ui.download(excel_bytes, filename)
                    ui.notify('Export complete!', type='positive')
                    export_dialog.close()
            except Exception as e:
                with client:
                    content_el.set_visibility(True)
                    loading_el.set_visibility(False)
                    ui.notify(f'Export failed: {str(e)}', type='negative')

        async def export_filtered(client):
            try:
                with client:
                    content_el.set_visibility(False)
                    loading_el.set_visibility(True)
                
                dataset = ctx.datasets.get(session['dataset_id'])
                filename = f"{dataset.source_filename or 'grid'}_analysis_export.xlsx"
                
                excel_bytes = await asyncio.to_thread(
                    export_grid_to_excel,
                    ctx, session['dataset_id'], filename,
                    True, view_state['min_real_mm'], nominal_mm
                )
                
                with client:
                    ui.download(excel_bytes, filename)
                    ui.notify('Export complete!', type='positive')
                    export_dialog.close()
            except Exception as e:
                with client:
                    content_el.set_visibility(True)
                    loading_el.set_visibility(False)
                    ui.notify(f'Export failed: {str(e)}', type='negative')
        
        # Wire buttons to handlers
        original_btn.on('click', lambda c=context.client: asyncio.create_task(export_original(c)))
        if filtered_btn:
            filtered_btn.on('click', lambda c=context.client: asyncio.create_task(export_filtered(c)))
        
        export_dialog.open()
    
    def go_calc():
        if grid_ref['flush']:
            grid_ref['flush']()
            
        ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
    
    def save_and_return():
        if grid_ref['flush']:
            grid_ref['flush']()
            
        ui.navigate.to('/')
    
    # Status chip container reference
    status_chip_container = {'el': None}
    
    def get_status_info():
        """Get current session status."""
        fresh_session = ctx.session_service.get_session(session_id)
        if not fresh_session:
            return ('no-results', 'pending', 'No Session')
        
        grid_changed = False
        if fresh_session.get('dataset_id'):
            current_dataset_hash = ctx.datasets.get_hash(fresh_session['dataset_id'])
            stored_grid_hash = fresh_session.get('grid_hash')
            if stored_grid_hash is None and fresh_session.get('current_results'):
                grid_changed = True
            elif stored_grid_hash and current_dataset_hash != stored_grid_hash:
                grid_changed = True
        
        needs_recalc = ctx.session_service._check_needs_recalc_fast(fresh_session)
        has_results = bool(fresh_session.get('current_results'))
        
        if grid_changed:
            return ('needs-calc', 'warning', 'Grid Changed')
        elif needs_recalc and has_results:
            return ('needs-calc', 'warning', 'Needs Recalc')
        elif has_results:
            return ('calculated', 'check_circle', 'Calculated')
        else:
            return ('no-results', 'pending', 'No Results')
    

    with ui.element('div').classes(f'sticky top-0 z-50 pt-2 pb-2 {CONTAINER_CLASS}'):
        with ui.card().classes('w-full rounded-lg').props('bordered'):
            with ui.element('div').classes('grid-toolbar'):
            
                # --- Section 1: Session Info ---

                with ui.element('div').classes('toolbar-section'):
                    ui.button(icon='arrow_back', on_click=lambda: ui.run_javascript('if (history.length > 1) { history.back(); } else { window.location.href = "/"; }')).props('flat round dense').classes('text-gray-600')
                    ui.element('div').classes('w-px h-6 bg-gray-300')
                    
                    ui.icon('folder_open', size='18px').classes('text-gray-500')
                    with ui.element('div').classes('session-info'):
                        # Full session name without truncation
                        session_name = session.get('name', 'Analysis')
                        ui.label(session_name).classes('session-name')
                        
                        if session.get('dataset_id'):
                            dataset = ctx.datasets.get(session['dataset_id'])
                            filename = dataset.source_filename or 'Grid'
                            ui.label(f'•').classes('text-gray-400')
                            ui.label(filename).classes('filename')
                            # shape[1] counts the Position label column, which is
                            # not a measurement - report the grid, not the frame
                            ui.label(f'{dataset.df.shape[0]}×{dataset.df.shape[1] - 1}').classes('grid-size')
                    
                    status_class, status_icon_name, status_text = get_status_info()
                    with ui.element('div').classes(f'status-chip {status_class}') as status_chip_el:
                        status_chip_icon = ui.icon(status_icon_name, size='14px')
                        status_chip_label = ui.label(status_text)

                    def refresh_status_chip():
                        sc, si, st = get_status_info()
                        status_chip_el.classes(
                            remove='needs-calc calculated no-results',
                            add=sc
                        )
                        status_chip_icon.props(f'name={si}')
                        status_chip_label.set_text(st)
                
                # --- Section 2: Grid Controls (LEFT side tools) ---
                with ui.element('div').classes('toolbar-section'):
                    # Scale with value indicator
                    with ui.element('div').classes('scale-control'):
                        grid_scale = ui.slider(min=50, max=250, value=100, step=10).props('dense').style('width: 120px;')
                        scale_label = ui.label('100%').classes('scale-value')
                        
                        def update_scale_label():
                            scale_label.set_text(f'{int(grid_scale.value)}%')
                        grid_scale.on('update:model-value', lambda: update_scale_label())
                    
                    # Fit buttons - using ui.button with flat styling
                    fit_btn = ui.button(icon='width_normal', on_click=lambda: None).props('flat dense round').classes('icon-btn')
                    fit_btn.tooltip('Fit to headers')
                    
                    autofit_btn = ui.button(icon='fit_screen', on_click=lambda: None).props('flat dense round').classes('icon-btn')
                    autofit_btn.tooltip('Auto-fit columns')
                    
                    # Export
                    export_btn = ui.button(icon='download', on_click=show_export_menu).props('flat dense round').classes('icon-btn')
                    export_btn.tooltip('Export to Excel')
                    
                    view3d_btn = ui.button(icon='view_in_ar', on_click=lambda: show_3d_pipe_dialog(ctx, session.get('dataset_id'), view3d_btn)).props('flat dense round').classes('icon-btn')
                    view3d_btn.tooltip('3D Visualization')
                
                # --- Spacer ---
                ui.element('div').style('flex: 1;')
                
                # --- Section 3: View Mode + Cleanliness (CENTER-RIGHT) ---
                with ui.element('div').classes('toolbar-section no-border'):
                    # View toggle using ui.button_group or individual buttons
                    with ui.row().classes('view-toggle'):
                        btn_raw = ui.button('RAW', on_click=lambda: handle_view_mode_change('raw')).props('flat dense unelevated').classes('view-toggle-btn active')
                        cleanliness_refs['btn_raw'] = btn_raw
                        
                        btn_filtered = ui.button('FILTERED', on_click=lambda: handle_view_mode_change('filtered')).props('flat dense unelevated').classes('view-toggle-btn')
                        cleanliness_refs['btn_filtered'] = btn_filtered
                        if not view_state['nominal_mm']:
                            btn_filtered.style('opacity: 0.35; cursor: not-allowed;')
                            btn_filtered.props('disable')
                        
                        btn_analysis = ui.button('ANALYSIS', on_click=lambda: handle_view_mode_change('analysis')).props('flat dense unelevated').classes('view-toggle-btn')
                        cleanliness_refs['btn_analysis'] = btn_analysis
                        if not view_state['min_real_mm']:
                            btn_analysis.style('opacity: 0.35; cursor: not-allowed;')
                            btn_analysis.props('disable')
                    
                    # Cleanliness badge
                    cleanliness_refs['badge'] = ui.element('div').classes('cleanliness-badge warning')
                    cleanliness_refs['badge'].on('click', show_cleanliness_popover)
                    with cleanliness_refs['badge']:
                        ui.icon('analytics', size='18px')
                        cleanliness_refs['badge_pct'] = ui.label('--%')
                
                # --- Section 4: Primary Actions (FAR RIGHT) ---
                with ui.element('div').classes('toolbar-section no-border').style('padding-left: 16px;'):
                    # Calculations button (primary action)
                    ui.button('Calculations', icon='calculate', on_click=go_calc).props('unelevated').classes('action-btn primary')
                    
                    # Save status
                    with ui.element('div').classes('status-chip saved').style('margin-left: 12px;'):
                        save_status_icon = ui.icon('cloud_done', size='16px')
                        save_status = ui.label('Saved')
    
    # Container for grid or upload

    with ui.element('div').classes(CONTAINER_CLASS):
        grid_container = ui.column().classes('w-full')
    
    def _wire_toolbar(grid, apply_cell_scale, flush_now):
        """Wire toolbar buttons to grid actions."""
        grid_scale.on('update:model-value', lambda: apply_cell_scale(int(grid_scale.value)))
        fit_btn.on('click', lambda: grid.run_grid_method('columnApi?.autoSizeAllColumns?.()'))
        autofit_btn.on('click', lambda: grid.run_grid_method('api?.autoSizeAllColumns?.()'))
    
    def _bind_palette_actions(grid):
        """Bind command palette actions."""
        def on_palette_row(e):
            try:
                row = palette['grid'].options['api'].getSelectedRows()[0]
            except Exception:
                row = None
            if not row:
                return
            
            if row.get('route') == '/':
                ui.navigate.to('/')
            elif row.get('route') == '/calc':
                ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
            elif row.get('action') == 'fit':
                grid.run_grid_method('columnApi?.autoSizeAllColumns?.()')
            elif row.get('action') == 'export':
                ui.run_javascript("window.dispatchEvent(new CustomEvent('ut:export'))")
            palette['close']()
        
        palette['grid'].on('rowClicked', on_palette_row)
    
    def apply_view_filter(df: pd.DataFrame, mode: str) -> pd.DataFrame:
        """Apply filtering based on view mode."""
        if mode == 'raw':
            return df
        
        filtered_df = df.copy()
        numeric_cols = filtered_df.columns[1:]
        
        for col in numeric_cols:
            # Always filter empty/negative (for both filtered and analysis modes)
            if mode in ('filtered', 'analysis'):
                # Negative values -> blank
                mask_negative = filtered_df[col] < 0
                filtered_df.loc[mask_negative, col] = None
                
                # Above the Upper Reading Limit -> blank
                if view_state['nominal_mm']:
                    threshold = view_state['nominal_mm'] * view_state['upper_limit_factor']
                    mask_above = filtered_df[col] > threshold
                    filtered_df.loc[mask_above, col] = None
            
            # Additional filter for analysis mode
            if mode == 'analysis' and view_state['min_real_mm']:
                mask_below = filtered_df[col] < view_state['min_real_mm']
                filtered_df.loc[mask_below, col] = None
        
        return filtered_df
    
    def load_and_display_dataset(dataset_id: str):
        """Load dataset and build grid with view mode filtering."""
        
        # Store original dataset ID
        view_state['original_dataset_id'] = dataset_id
        
        dataset = ctx.datasets.get(dataset_id)
        if not dataset:
            ui.notify(f'Dataset {dataset_id} not found', type='error')
            return
        
        mode = view_state['mode']
        
        # Apply filtering based on mode
        if mode == 'raw':
            display_dataset_id = dataset_id
        else:
            # Create filtered DataFrame
            filtered_df = apply_view_filter(dataset.df, mode)
            

            temp_dataset = ctx.datasets.open_dataframe(
                filtered_df,
                source_filename=f"{dataset.source_filename}_{mode}",
                persist=False
            )
            display_dataset_id = temp_dataset.id
            
            # Clean up previous temp dataset

            if view_state['temp_dataset_id'] and view_state['temp_dataset_id'] != temp_dataset.id:
                ctx.datasets.cache.pop(view_state['temp_dataset_id'], None)
            
            view_state['temp_dataset_id'] = temp_dataset.id
        
        # Calculate cleanliness on original data
        calculate_and_update_cleanliness(dataset_id)
        
        # Clear and rebuild grid
        grid_container.clear()
        with grid_container:

            nominal_mm = view_state.get('nominal_mm')
            if nominal_mm:
                active_bands = [
                    Band(0,                  nominal_mm * 0.60, 'ef4444', 'FFFFFF'),
                    Band(nominal_mm * 0.60,  nominal_mm * 0.82, 'f97316', 'FFFFFF'),
                    Band(nominal_mm * 0.82,  nominal_mm * 0.88, 'fbbf24', '000000'),
                    Band(nominal_mm * 0.88,  nominal_mm * 0.94, 'fde047', '000000'),
                    Band(nominal_mm * 0.94,  nominal_mm * 0.995,'84cc16', '000000'),
                    Band(nominal_mm * 0.995, nominal_mm * 1.05, '22c55e', 'FFFFFF'),
                    Band(nominal_mm * 1.05,  nominal_mm * 2.0,  '10b981', 'FFFFFF'),
                ]
            else:
                active_bands = DEFAULT_BANDS

            grid, apply_cell_scale, flush_now = build_grid(
                dataset_id=display_dataset_id,
                headers=list(ctx.datasets.get(display_dataset_id).df.columns),
                bands=active_bands
            )
            
            grid_ref.update({
                'grid': grid,
                'apply': apply_cell_scale,
                'flush': flush_now
            })
            
            _wire_toolbar(grid, apply_cell_scale, flush_now)
            _bind_palette_actions(grid)
            
            # Only enable editing in RAW mode
            if mode == 'raw':
                def mark_modified(e):
                    if save_status.text != 'modified':
                        save_status.set_text('modified')
                    # Note: cleanliness recalculation deferred to auto_save for performance
                
                grid.on('cellValueChanged', mark_modified)
                
                def auto_save():
                    if save_status.text == 'modified':
                        flush_now()
                        # Recalculate cleanliness after save (not on every edit)
                        calculate_and_update_cleanliness(dataset_id)
                        refresh_status_chip()
                        ui.timer(0.3, lambda: save_status.set_text('saved'), once=True)
                
                ui.timer(3.0, auto_save)

    
    def show_3d_pipe_dialog(ctx, dataset_id: str, btn=None):
        if view_state.get('plotter_open'):
            ui.notify('3D viewer already open', type='warning')
            return

        if not dataset_id:
            ui.notify('No dataset loaded', type='warning')
            return

        view_state['plotter_open'] = True
        if btn:
            btn.disable()
            btn.tooltip('3D viewer is open')

        ui.notify('Opening 3D viewer...', type='info')

        # Extract all data on main thread before spawning process
        dataset = ctx.datasets.get(dataset_id)
        filtered_df = apply_view_filter(dataset.df, 'filtered')
        grid_data = filtered_df.iloc[:, 1:].values.tolist()
        nominal_mm = view_state['nominal_mm'] or 15.875
        inner_radius_mm = 100
        source_filename = dataset.source_filename or 'Dataset'

        with ctx.db.get_connection() as conn:
            session_row = conn.execute(
                "SELECT current_inputs FROM sessions WHERE dataset_id = ? ORDER BY created_at DESC LIMIT 1",
                (dataset_id,)
            ).fetchone()
        if session_row and session_row['current_inputs']:
            import json
            inputs = json.loads(session_row['current_inputs'])
            inner_radius_mm = inputs.get('inner_radius_in', 4.0) * 25.4

        import multiprocessing
        import threading

        def run_process():
            proc = multiprocessing.Process(
                target=_run_3d_viewer,
                args=(grid_data, nominal_mm, inner_radius_mm, source_filename),
                daemon=True
            )
            proc.start()
            proc.join()
            view_state['plotter_open'] = False
            if btn:
                btn.enable()
                btn.tooltip('3D Visualization')

        thread = threading.Thread(target=run_process, daemon=True)
        thread.start()


    def on_upload(e: events.UploadEventArguments):
        """Handle file upload."""
        from app.utils.grid_parser import parse_measurement_file

        content = e.content.read()

        try:
            df_display = parse_measurement_file(content, e.name)
        except Exception as ex:
            # Previously any parse failure escaped into NiceGUI's upload
            # handler, leaving the screen with no feedback at all.
            ui.notify(f'Could not read {e.name}: {ex}', type='negative')
            return

        ds = ctx.datasets.open_dataframe(df_display, source_filename=e.name)

        ctx.session_service.update_session(session_id, {
            'dataset_id': ds.id,
            'grid_hash': None,
            'current_results': None
        })

        save_status.set_text('saved')
        ui.notify(f'Loaded: {e.name}', type='positive')

        load_and_display_dataset(ds.id)
    
    # Check if session has a dataset
    if session.get('dataset_id'):
        load_and_display_dataset(session['dataset_id'])
    else:
        # Show upload interface
        with grid_container:
            with ui.element('div').classes('w-full p-8'):
                with ui.element('div').classes('upload-zone'):
                    with ui.element('div').classes('upload-content'):
                        ui.html('''
                            <svg class="upload-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M7 10L12 5L17 10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                                <path d="M12 5V15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                                <path d="M20 16V20C20 20.5523 19.5523 21 19 21H5C4.44772 21 4 20.5523 4 20V16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                            </svg>
                        ''')
                        
                        ui.label('Drop your file here').classes('text-2xl font-semibold text-gray-800 mb-2')
                        ui.label('or click to browse').classes('text-base text-gray-500 mb-6')
                        
                        with ui.element('div').classes('flex justify-center mb-4'):
                            upload = ui.upload(
                                auto_upload=True,
                                on_upload=on_upload,
                                multiple=False
                            ).props('accept=".csv,.xlsx,.xls" flat bordered color=primary')
                            upload._props['label'] = 'Choose File'
                        
                        with ui.element('div').classes('text-center'):
                            ui.label('SUPPORTED FORMATS').classes('text-xs text-gray-500 uppercase tracking-wide font-medium mb-2')
                            with ui.element('div').classes('file-types justify-center'):
                                with ui.element('div').classes('file-type-badge'):
                                    ui.label('CSV')
                                with ui.element('div').classes('file-type-badge'):
                                    ui.label('Excel (.xlsx)')
                                with ui.element('div').classes('file-type-badge'):
                                    ui.label('Excel (.xls)')
                        
                        with ui.element('div').classes('mt-8 p-4 bg-blue-50 rounded-lg max-w-md mx-auto'):
                            with ui.row().classes('items-start gap-2'):
                                ui.icon('info', size='20px').classes('text-blue-600 mt-0.5')
                                with ui.column().classes('gap-1'):
                                    ui.label('Expected format').classes('text-sm font-medium text-blue-900')
                                    ui.html('<div class="text-xs text-blue-700">Grid data with row/column headers. Data typically starts at row 7 for CSV or row 23 for special Excel formats.</div>')


# Add new entry point for creating new session
@screen('/corrosion/lml/single')
def single_analysis_entry(ctx):
    """Entry point that creates a new session."""
    session_id = ctx.session_service.create_session(
        session_type='single',
        name=f'Analysis {datetime.now().strftime("%Y-%m-%d %H:%M")}'
    )
    
    ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
