# app/services/special/pipe_3d_visualizer.py

from typing import List, Tuple
import numpy as np
from nicegui import ui
from stl import mesh as stl_mesh
import tempfile 
import os

def get_color_from_thickness(thickness_mm: float, nominal_mm: float) -> str:
    """
    Map thickness to color using same thresholds as grid coloring.
    Returns hex color string.
    """
    if thickness_mm is None or np.isnan(thickness_mm):
        return '#cccccc'  # Gray for missing data
    
    # VBA color thresholds
    aa = 0
    ab = (1 - 0.36) * nominal_mm
    ac = (1 - 0.125) * nominal_mm
    ad = (1 - 0.06) * nominal_mm
    af = (1 + 0.06) * nominal_mm
    ag = (1 + 0.125) * nominal_mm
    ah = (1 + 0.36) * nominal_mm
    
    # Color mapping (matching VBA ColorIndex)
    if thickness_mm <= aa or thickness_mm == 0:
        return '#ffffff'  # White (ColorIndex 2)
    elif aa < thickness_mm <= ab:
        return '#000000'  # Black (ColorIndex 1)
    elif ab < thickness_mm <= ac:
        return '#ff0000'  # Red (ColorIndex 3)
    elif ac < thickness_mm <= ad:
        return '#ffff00'  # Yellow (ColorIndex 6)
    elif ad < thickness_mm <= nominal_mm:
        return '#00ff00'  # Green (ColorIndex 10)
    elif nominal_mm < thickness_mm <= af:
        return '#0000ff'  # Blue (ColorIndex 5)
    elif af < thickness_mm <= ag:
        return '#ff00ff'  # Magenta (ColorIndex 18)
    elif ag < thickness_mm < ah:
        return '#00ffff'  # Cyan (ColorIndex 26)
    else:
        return '#808080'  # Gray for outliers


def create_pipe_3d_model(grid_data: List[List[float]], nominal_mm: float, 
                        inner_radius_mm: float = 100) -> ui.scene:
    """
    Create 3D pipe visualization from thickness grid.
    
    Args:
        grid_data: Grid of thickness values [axial_rows][circum_cols]
        nominal_mm: Nominal wall thickness
        inner_radius_mm: Inner radius of pipe
        
    Returns:
        ui.scene with 3D pipe model
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    # Scale factor for visualization
    axial_length = num_axial * 10  # 10mm per axial position
    
    scene = ui.scene(width='100%', height='600', 
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    # Camera setup - view from angle
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 3,
        z=inner_radius_mm * 2,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    # Create pipe segments
    segment_height = axial_length / num_axial
    angle_step = 2 * np.pi / num_circum
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j] if grid_data[i][j] is not None else np.nan
            
            # Skip invalid data
            if thickness is None or np.isnan(thickness):
                continue
            
            # Calculate position
            angle = j * angle_step
            x_pos = i * segment_height + segment_height / 2
            y_pos = inner_radius_mm * np.cos(angle)
            z_pos = inner_radius_mm * np.sin(angle)
            
            # Get color based on thickness
            color = get_color_from_thickness(thickness, nominal_mm)
            
            # Create box segment (approximation of cylinder segment)
            with scene.group().move(x=x_pos, y=y_pos, z=z_pos):
                # Rotate to face center
                box = scene.box(
                    segment_height * 0.9,  # length along axis
                    thickness,              # wall thickness (radial)
                    inner_radius_mm * angle_step  # width (circumferential)
                ).material(color, opacity=0.9)
                
                # Rotate to align with cylinder
                box.rotate(0, 0, angle)
    
    # Add axes helper
    scene.axes_helper(size=inner_radius_mm / 2)
    
    # Add legend
    with scene.group().move(x=-50, y=inner_radius_mm * 1.5, z=0):
        legend_items = [
            ('Critical (<64%)', '#000000'),
            ('Severe (64-87.5%)', '#ff0000'),
            ('Warning (87.5-94%)', '#ffff00'),
            ('Caution (94-100%)', '#00ff00'),
            ('Nominal', '#0000ff'),
            ('Above Nominal', '#ff00ff'),
        ]
        
        for idx, (label, color) in enumerate(legend_items):
            z_offset = idx * 15
            scene.box(10, 5, 5).move(z=z_offset).material(color)
            scene.text(label, 'color: white; background: rgba(0,0,0,0.7); padding: 2px 5px; border-radius: 3px') \
                .move(x=15, z=z_offset)
    
    return scene


# def create_cylindrical_pipe_3d(grid_data: List[List[float]], nominal_mm: float,
#                                inner_radius_mm: float = 100) -> ui.scene:
#     """
#     Create realistic cylindrical pipe using THREE.js geometry.
#     Uses point cloud for better performance with large grids.
#     """
#     num_axial = len(grid_data)
#     num_circum = len(grid_data[0]) if grid_data else 0
    
#     # Calculate dimensions
#     axial_length = num_axial * 5  # 5mm per position
    
#     scene = ui.scene(width='100%', height='600',
#                      background_color='#1a1a1a',
#                      grid=False).classes('w-full')
    
#     # Setup camera
#     scene.move_camera(
#         x=axial_length * 0.5,
#         y=-inner_radius_mm * 2.5,
#         z=inner_radius_mm * 1.5,
#         look_at_x=axial_length * 0.5,
#         look_at_y=0,
#         look_at_z=0
#     )
    
#     # Generate point cloud data
#     points = []
#     colors = []
    
#     angle_step = 2 * np.pi / num_circum
#     axial_step = axial_length / num_axial
    
#     for i in range(num_axial):
#         for j in range(num_circum):
#             thickness = grid_data[i][j]
            
#             if thickness is None or np.isnan(thickness):
#                 continue
            
#             angle = j * angle_step
#             x = i * axial_step
#             y = inner_radius_mm * np.cos(angle)
#             z = inner_radius_mm * np.sin(angle)
            
#             points.append([x, y, z])
            
#             # Get RGB color (0-1 range)
#             hex_color = get_color_from_thickness(thickness, nominal_mm)
#             r = int(hex_color[1:3], 16) / 255
#             g = int(hex_color[3:5], 16) / 255
#             b = int(hex_color[5:7], 16) / 255
#             colors.append([r, g, b])
    
#     # Create point cloud
#     if points:
#         scene.point_cloud(points, colors, point_size=3)
    
#     # Add axes
#     scene.axes_helper(inner_radius_mm / 3)
    
#     # Add title
#     scene.text('3D Pipe Model - Thickness Distribution', 
#                'color: white; font-size: 20px; background: rgba(0,0,0,0.8); padding: 10px; border-radius: 5px') \
#         .move(x=axial_length * 0.5, y=inner_radius_mm * 1.8, z=0)
    
#     return scene

def create_point_cloud_view(grid_data: List[List[float]], nominal_mm: float,
                           inner_radius_mm: float = 100) -> ui.scene:
    """
    Point cloud visualization - fast overview of thickness distribution.
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    axial_length = num_axial * 5
    
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    points = []
    colors = []
    
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness):
                continue
            
            angle = j * angle_step
            x = i * axial_step
            y = inner_radius_mm * np.cos(angle)
            z = inner_radius_mm * np.sin(angle)
            
            points.append([x, y, z])
            
            hex_color = get_color_from_thickness(thickness, nominal_mm)
            r = int(hex_color[1:3], 16) / 255
            g = int(hex_color[3:5], 16) / 255
            b = int(hex_color[5:7], 16) / 255
            colors.append([r, g, b])
    
    if points:
        scene.point_cloud(points, colors, point_size=3)
    
    scene.axes_helper(inner_radius_mm / 3)
    
    scene.text('Point Cloud View - Quick Overview', 
               'color: white; font-size: 18px; background: rgba(0,0,0,0.8); padding: 10px; border-radius: 5px') \
        .move(x=axial_length * 0.5, y=inner_radius_mm * 1.8, z=0)
    
    return scene


def create_thickness_blocks_view(grid_data: List[List[float]], nominal_mm: float,
                                 inner_radius_mm: float = 100) -> ui.scene:
    """
    Realistic thickness visualization - shows actual wall thickness as 3D blocks.
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    axial_length = num_axial * 5
    
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness) or thickness <= 0:
                continue
            
            angle = j * angle_step
            radius_to_center = inner_radius_mm + (thickness / 2)
            
            x = i * axial_step
            y = radius_to_center * np.cos(angle)
            z = radius_to_center * np.sin(angle)
            
            color = get_color_from_thickness(thickness, nominal_mm)
            
            box_length = axial_step * 0.95
            box_thickness = thickness  # Actual thickness!
            box_width = radius_to_center * angle_step * 0.95
            
            with scene.group().move(x=x, y=y, z=z):
                box = scene.box(
                    box_length,
                    box_thickness,
                    box_width
                ).material(color, opacity=0.9)
                box.rotate(0, 0, angle)
    
    scene.axes_helper(inner_radius_mm / 3)
    
    scene.text(
        f'Thickness Blocks View - Actual Wall Thickness (Nominal: {nominal_mm:.1f}mm)', 
        'color: white; font-size: 18px; background: rgba(0,0,0,0.8); padding: 10px; border-radius: 5px'
    ).move(x=axial_length * 0.5, y=-inner_radius_mm * 2.2, z=0)
    
    return scene








# app/services/pipe_3d_visualizer.py - ADD NEW FUNCTION:

# app/services/pipe_3d_visualizer.py - REPLACE create_instanced_thickness_view:

def create_instanced_thickness_view(grid_data: List[List[float]], nominal_mm: float,
                                   inner_radius_mm: float = 100) -> ui.scene:
    """
    High-performance thickness visualization using InstancedMesh.
    Can handle full resolution grids (10k+ segments).
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    axial_length = num_axial * 5
    
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    # Prepare instance data
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    instances_data = []
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness) or thickness <= 0:
                continue
            
            angle = j * angle_step
            radius_to_center = inner_radius_mm + (thickness / 2)
            
            x = i * axial_step
            y = radius_to_center * np.cos(angle)
            z = radius_to_center * np.sin(angle)
            
            # Get color
            hex_color = get_color_from_thickness(thickness, nominal_mm)
            r = int(hex_color[1:3], 16) / 255
            g = int(hex_color[3:5], 16) / 255
            b = int(hex_color[5:7], 16) / 255
            
            # Box dimensions
            box_length = axial_step * 0.95
            box_thickness = thickness
            box_width = radius_to_center * angle_step * 0.95
            
            instances_data.append({
                'position': [x, y, z],
                'rotation': [0, 0, angle],
                'scale': [box_length, box_thickness, box_width],
                'color': [r, g, b]
            })
    
    # Add axes and title first
    scene.axes_helper(inner_radius_mm / 3)
    
    scene.text(
        f'Full Resolution - {len(instances_data):,} segments (Nominal: {nominal_mm:.1f}mm)', 
        'color: white; font-size: 18px; background: rgba(0,0,0,0.8); padding: 10px; border-radius: 5px'
    ).move(x=axial_length * 0.5, y=-inner_radius_mm * 2.2, z=0)
    
    # ✅ Inject JavaScript with better scene detection and polling
    import json
    instances_json = json.dumps(instances_data)
    
    # Wait longer and use polling
    ui.timer(1.0, lambda: ui.run_javascript(f"""
    (async function() {{
        const THREE = window.THREE;
        
        // ✅ Poll for scene to be ready (max 5 seconds)
        async function waitForScene() {{
            for (let i = 0; i < 50; i++) {{
                const sceneElements = document.querySelectorAll('.nicegui-scene');
                if (sceneElements.length > 0) {{
                    const sceneElement = sceneElements[sceneElements.length - 1];
                    if (sceneElement.scene && sceneElement.camera && sceneElement.renderer) {{
                        console.log('Scene ready!');
                        return sceneElement;
                    }}
                }}
                console.log(`Waiting for scene... attempt ${{i + 1}}/50`);
                await new Promise(resolve => setTimeout(resolve, 100));
            }}
            console.error('Timeout waiting for scene');
            return null;
        }}
        
        const sceneElement = await waitForScene();
        if (!sceneElement) return;
        
        const scene = sceneElement.scene;
        
        console.log('Adding lights...');
        
        // ✅ Add lighting first
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        scene.add(ambientLight);
        
        const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
        dirLight.position.set(500, 500, 500);
        scene.add(dirLight);
        
        console.log('Creating instanced mesh...');
        
        const instances = {instances_json};
        const count = instances.length;
        
        if (count === 0) {{
            console.warn('No instances to render');
            return;
        }}
        
        // Create geometry and material
        const geometry = new THREE.BoxGeometry(1, 1, 1);
        const material = new THREE.MeshStandardMaterial({{
            vertexColors: true,
            metalness: 0.1,
            roughness: 0.8
        }});
        
        // Create instanced mesh
        const mesh = new THREE.InstancedMesh(geometry, material, count);
        
        // Prepare for colors
        const colors = [];
        
        // Set transform and color for each instance
        const matrix = new THREE.Matrix4();
        const position = new THREE.Vector3();
        const quaternion = new THREE.Quaternion();
        const scale = new THREE.Vector3();
        const euler = new THREE.Euler();
        
        for (let i = 0; i < count; i++) {{
            const inst = instances[i];
            
            position.set(inst.position[0], inst.position[1], inst.position[2]);
            euler.set(inst.rotation[0], inst.rotation[1], inst.rotation[2]);
            quaternion.setFromEuler(euler);
            scale.set(inst.scale[0], inst.scale[1], inst.scale[2]);
            
            matrix.compose(position, quaternion, scale);
            mesh.setMatrixAt(i, matrix);
            
            // Store colors
            colors.push(inst.color[0], inst.color[1], inst.color[2]);
        }}
        
        // Add color attribute
        geometry.setAttribute('color', 
            new THREE.InstancedBufferAttribute(new Float32Array(colors), 3)
        );
        
        mesh.instanceMatrix.needsUpdate = true;
        
        // Add to scene
        scene.add(mesh);
        
        console.log(`Successfully added ${{count}} instanced boxes`);
        
        // Force render
        sceneElement.renderer.render(scene, sceneElement.camera);
    }})();
    """), once=True)
    
    return scene

# app/services/pipe_3d_visualizer.py - SIMPLER APPROACH

async def create_thickness_blocks_async(grid_data: List[List[float]], nominal_mm: float,
                                       inner_radius_mm: float = 100) -> ui.scene:
    """
    Create thickness blocks view - uses simple boxes with subsampling for large grids.
    """
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    total_points = num_axial * num_circum
    
    # ✅ Subsample if too large (cap at 3000 boxes)
    MAX_BOXES = 3000
    sample_rate = 1
    
    if total_points > MAX_BOXES:
        import math
        sample_rate = math.ceil(math.sqrt(total_points / MAX_BOXES))
        sampled_grid = [row[::sample_rate] for row in grid_data[::sample_rate]]
        sampled_points = len(sampled_grid) * len(sampled_grid[0])
        
        ui.notify(f'Subsampling: {total_points:,} -> {sampled_points:,} points (every {sample_rate})', 
                 type='info', timeout=3000)
        
        grid_data = sampled_grid
        num_axial = len(grid_data)
        num_circum = len(grid_data[0])
    
    axial_length = num_axial * 5
    
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    # Create boxes directly (simpler and more reliable)
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness) or thickness <= 0:
                continue
            
            angle = j * angle_step
            radius_to_center = inner_radius_mm + (thickness / 2)
            
            x = i * axial_step
            y = radius_to_center * np.cos(angle)
            z = radius_to_center * np.sin(angle)
            
            # Get color
            hex_color = get_color_from_thickness(thickness, nominal_mm)
            
            # Box dimensions
            box_length = axial_step * 0.95
            box_thickness = thickness  # Actual wall thickness
            box_width = radius_to_center * angle_step * 0.95
            
            # Create box
            with scene.group().move(x=x, y=y, z=z):
                box = scene.box(box_length, box_thickness, box_width).material(hex_color, opacity=0.9)
                box.rotate(0, 0, angle)
    
    scene.axes_helper(inner_radius_mm / 3)
    
    actual_boxes = sum(1 for row in grid_data for val in row if val and not np.isnan(val) and val > 0)
    
    scene.text(
        f'{actual_boxes:,} segments (Sample rate: 1:{sample_rate}) - Nominal: {nominal_mm:.1f}mm', 
        'color: white; font-size: 16px; background: rgba(0,0,0,0.8); padding: 8px; border-radius: 5px'
    ).move(x=axial_length * 0.5, y=-inner_radius_mm * 2.2, z=0)
    
    return scene


# app/services/pipe_3d_visualizer.py - ADD THIS NEW FUNCTION:

# app/services/pipe_3d_visualizer.py

async def create_cylindrical_pipe_surface(grid_data: List[List[float]], nominal_mm: float,
                                         inner_radius_mm: float = 100) -> ui.scene:
    """
    Create a continuous cylindrical pipe surface with thickness mapped as vertex colors.
    """
    import json
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    axial_length = num_axial * 5
    
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    # Prepare vertex data
    vertices = []
    colors = []
    
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness) or thickness <= 0:
                thickness = nominal_mm
            
            angle = j * angle_step
            
            x = i * axial_step
            y = inner_radius_mm * np.cos(angle)
            z = inner_radius_mm * np.sin(angle)
            
            vertices.append([x, y, z])
            
            hex_color = get_color_from_thickness(thickness, nominal_mm)
            r = int(hex_color[1:3], 16) / 255
            g = int(hex_color[3:5], 16) / 255
            b = int(hex_color[5:7], 16) / 255
            colors.append([r, g, b])
    
    # Create faces
    faces = []
    for i in range(num_axial - 1):
        for j in range(num_circum):
            j_next = (j + 1) % num_circum
            
            v0 = i * num_circum + j
            v1 = i * num_circum + j_next
            v2 = (i + 1) * num_circum + j
            v3 = (i + 1) * num_circum + j_next
            
            faces.append([v0, v1, v2])
            faces.append([v1, v3, v2])
    
    scene.axes_helper(inner_radius_mm / 3)
    
    scene.text(
        f'Pipe Surface - {len(vertices):,} vertices, {len(faces):,} faces', 
        'color: white; font-size: 16px; background: rgba(0,0,0,0.8); padding: 8px; border-radius: 5px'
    ).move(x=axial_length * 0.5, y=-inner_radius_mm * 2.2, z=0)
    
    # ✅ Wait for scene AND extra delay for DOM
    await scene.initialized()
    
    # Prepare JSON data
    vertices_json = json.dumps(vertices)
    colors_json = json.dumps(colors)
    faces_json = json.dumps(faces)
    
    # ✅ Use timer with longer delay to ensure DOM is ready
    def inject_geometry():
        ui.run_javascript(f"""
        (function() {{
            console.log('Looking for scene element...');
            
            const sceneElements = document.querySelectorAll('.nicegui-scene');
            console.log('Found scene elements:', sceneElements.length);
            
            if (sceneElements.length === 0) {{
                console.error('No scene elements found!');
                // Try again after a delay
                setTimeout(arguments.callee, 500);
                return;
            }}
            
            const sceneElement = sceneElements[sceneElements.length - 1];
            console.log('Scene element:', sceneElement);
            console.log('Has scene:', !!sceneElement.scene);
            console.log('Has renderer:', !!sceneElement.renderer);
            console.log('Has camera:', !!sceneElement.camera);
            
            if (!sceneElement.scene) {{
                console.error('Scene not initialized yet, retrying...');
                setTimeout(arguments.callee, 500);
                return;
            }}
            
            const scene = sceneElement.scene;
            const THREE = window.THREE;
            
            console.log('Creating pipe geometry...');
            
            // Add lights
            scene.add(new THREE.AmbientLight(0xffffff, 0.5));
            const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
            dirLight.position.set(500, 500, 500);
            scene.add(dirLight);
            
            // Create geometry
            const geometry = new THREE.BufferGeometry();
            
            const vertices = {vertices_json};
            const vertexArray = new Float32Array(vertices.length * 3);
            for (let i = 0; i < vertices.length; i++) {{
                vertexArray[i * 3] = vertices[i][0];
                vertexArray[i * 3 + 1] = vertices[i][1];
                vertexArray[i * 3 + 2] = vertices[i][2];
            }}
            geometry.setAttribute('position', new THREE.BufferAttribute(vertexArray, 3));
            
            const colors = {colors_json};
            const colorArray = new Float32Array(colors.length * 3);
            for (let i = 0; i < colors.length; i++) {{
                colorArray[i * 3] = colors[i][0];
                colorArray[i * 3 + 1] = colors[i][1];
                colorArray[i * 3 + 2] = colors[i][2];
            }}
            geometry.setAttribute('color', new THREE.BufferAttribute(colorArray, 3));
            
            const faces = {faces_json};
            const indexArray = new Uint32Array(faces.length * 3);
            for (let i = 0; i < faces.length; i++) {{
                indexArray[i * 3] = faces[i][0];
                indexArray[i * 3 + 1] = faces[i][1];
                indexArray[i * 3 + 2] = faces[i][2];
            }}
            geometry.setIndex(new THREE.BufferAttribute(indexArray, 1));
            
            geometry.computeVertexNormals();
            
            const material = new THREE.MeshStandardMaterial({{
                vertexColors: true,
                side: THREE.DoubleSide,
                metalness: 0.2,
                roughness: 0.7
            }});
            
            const mesh = new THREE.Mesh(geometry, material);
            scene.add(mesh);
            
            console.log(`OK Pipe created: ${{vertices.length}} vertices, ${{faces.length}} faces`);
            
            if (sceneElement.renderer) {{
                sceneElement.renderer.render(scene, sceneElement.camera);
            }}
        }})();
        """)
    
    # ✅ Use timer with 1.5 second delay
    ui.timer(1.5, inject_geometry, once=True)
    
    return scene

def create_pipe_stl_view(grid_data: List[List[float]], nominal_mm: float,
                        inner_radius_mm: float = 100) -> ui.scene:
    """
    Create realistic pipe mesh as STL and display it.
    """
    from pathlib import Path
    
    num_axial = len(grid_data)
    num_circum = len(grid_data[0]) if grid_data else 0
    
    axial_length = num_axial * 5
    
    print(f"Creating STL mesh: {num_axial} x {num_circum} = {num_axial * num_circum} vertices")
    
    # Create vertices for OUTER surface
    vertices_list = []
    angle_step = 2 * np.pi / num_circum
    axial_step = axial_length / num_axial
    
    for i in range(num_axial):
        for j in range(num_circum):
            thickness = grid_data[i][j]
            
            if thickness is None or np.isnan(thickness) or thickness <= 0:
                thickness = nominal_mm
            
            angle = j * angle_step
            outer_radius = inner_radius_mm + thickness
            
            x = i * axial_step
            y = outer_radius * np.cos(angle)
            z = outer_radius * np.sin(angle)
            
            vertices_list.append([x, y, z])
    
    # Create faces
    faces_list = []
    for i in range(num_axial - 1):
        for j in range(num_circum):
            j_next = (j + 1) % num_circum
            
            v0 = i * num_circum + j
            v1 = i * num_circum + j_next
            v2 = (i + 1) * num_circum + j
            v3 = (i + 1) * num_circum + j_next
            
            faces_list.append([v0, v1, v2])
            faces_list.append([v1, v3, v2])
    
    print(f"Creating mesh with {len(faces_list)} faces...")
    
    # Create STL mesh
    vertices = np.array(vertices_list, dtype=np.float32)
    faces = np.array(faces_list, dtype=np.int32)
    
    pipe_mesh = stl_mesh.Mesh(np.zeros(len(faces), dtype=stl_mesh.Mesh.dtype))
    for i, face in enumerate(faces):
        for j in range(3):
            pipe_mesh.vectors[i][j] = vertices[face[j]]
    
    # ✅ Save to data directory (served by NiceGUI)
    static_dir = Path('data/temp_stl')
    static_dir.mkdir(parents=True, exist_ok=True)
    
    stl_filename = f'pipe_{id(grid_data)}.stl'
    stl_path = static_dir / stl_filename
    
    print(f"Saving STL to {stl_path}...")
    pipe_mesh.save(str(stl_path))
    
    # Create scene
    scene = ui.scene(width='100%', height='600',
                     background_color='#1a1a1a',
                     grid=False).classes('w-full')
    
    # ✅ Add this JavaScript to add lights after scene loads
    ui.run_javascript("""
    setTimeout(() => {
        const scenes = document.querySelectorAll('.nicegui-scene');
        if (scenes.length > 0) {
            const sceneEl = scenes[scenes.length - 1];
            if (sceneEl.scene) {
                const THREE = window.THREE;
                
                // Add ambient light
                const ambient = new THREE.AmbientLight(0xffffff, 0.6);
                sceneEl.scene.add(ambient);
                
                // Add directional lights from multiple angles
                const light1 = new THREE.DirectionalLight(0xffffff, 0.8);
                light1.position.set(500, 500, 500);
                sceneEl.scene.add(light1);
                
                const light2 = new THREE.DirectionalLight(0xffffff, 0.5);
                light2.position.set(-500, -500, 500);
                sceneEl.scene.add(light2);
                
                console.log('Lights added to scene');
            }
        }
    }, 1000);
    """)
    
    scene.move_camera(
        x=axial_length * 0.5,
        y=-inner_radius_mm * 2.5,
        z=inner_radius_mm * 1.5,
        look_at_x=axial_length * 0.5,
        look_at_y=0,
        look_at_z=0
    )
    
    # ✅ Load STL using relative path
    print(f"Loading STL into scene...")
    scene.stl(f'/data/temp_stl/{stl_filename}').material('#4488ff', opacity=0.95)
    
    scene.axes_helper(inner_radius_mm / 3)
    
    scene.text(
        f'Pipe Surface - {len(vertices_list):,} vertices', 
        'color: white; font-size: 16px; background: rgba(0,0,0,0.8); padding: 8px; border-radius: 5px'
    ).move(x=axial_length * 0.5, y=-inner_radius_mm * 2.2, z=0)
    
    # Cleanup after 30 seconds
    def cleanup():
        try:
            if stl_path.exists():
                stl_path.unlink()
                print(f"Cleaned up: {stl_path}")
        except Exception as e:
            print(f"Cleanup error: {e}")
    
    ui.timer(30.0, cleanup, once=True)
    
    return scene