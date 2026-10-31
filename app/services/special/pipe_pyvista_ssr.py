# app/services/special/pipe_pyvista_ssr.py
"""
PyVista Server-Side Rendering (SSR) for pipe visualization.
Renders 3D pipe on server using PyVista, streams images to browser.
User interactions (rotate/zoom/pan) trigger server re-renders.

This approach avoids:
- WebSocket complexity of full Trame
- CSP issues with inline scripts in iframes
- External CDN dependencies
"""

import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from pathlib import Path
import tempfile
import base64
import io
import json
import math
import hashlib
from dataclasses import dataclass, field
from threading import Lock


@dataclass
class CameraState:
    """Camera state for 3D view."""
    azimuth: float = 45.0      # Horizontal rotation angle (degrees)
    elevation: float = 30.0    # Vertical rotation angle (degrees)
    distance: float = 1.0      # Distance multiplier from focal point
    focal_point: Tuple[float, float, float] = (0, 0, 0)
    
    def to_dict(self) -> dict:
        return {
            'azimuth': self.azimuth,
            'elevation': self.elevation,
            'distance': self.distance,
            'focal_point': list(self.focal_point)
        }
    
    @classmethod
    def from_dict(cls, d: dict) -> 'CameraState':
        return cls(
            azimuth=d.get('azimuth', 45.0),
            elevation=d.get('elevation', 30.0),
            distance=d.get('distance', 1.0),
            focal_point=tuple(d.get('focal_point', [0, 0, 0]))
        )


class PyVistaSSRVisualizer:
    """
    Server-side rendering visualizer using PyVista.
    Manages mesh creation and renders images on demand.
    """
    
    def __init__(
        self, 
        grid_data: List[List[float]], 
        nominal_mm: float,
        inner_radius_mm: float = 100.0,
        window_size: Tuple[int, int] = (1200, 800)
    ):
        self.grid_data = grid_data
        self.nominal_mm = nominal_mm
        self.inner_radius_mm = inner_radius_mm
        self.window_size = window_size
        
        self.num_axial = len(grid_data)
        self.num_circum = len(grid_data[0]) if grid_data else 0
        self.axial_spacing = 5.0  # mm per axial position
        self.total_length = self.num_axial * self.axial_spacing
        
        # Camera state
        self.camera = CameraState()
        self._base_distance = None  # Will be calculated
        
        # Mesh cache
        self._mesh = None
        self._mesh_lock = Lock()
        
        # Data cache for hover info
        self._cell_data = None
        
    def _create_mesh(self):
        """Create the PyVista StructuredGrid mesh."""
        import pyvista as pv
        
        if self._mesh is not None:
            return self._mesh
        
        with self._mesh_lock:
            if self._mesh is not None:
                return self._mesh
            
            # Create theta and z arrays for cylindrical coordinates
            theta = np.linspace(0, 2 * np.pi, self.num_circum + 1)
            z = np.linspace(0, self.total_length, self.num_axial)
            
            # Create meshgrid
            theta_grid, z_grid = np.meshgrid(theta, z)
            
            # Initialize thickness array
            thickness_array = np.zeros((self.num_axial, self.num_circum + 1))
            
            # Fill thickness values
            for i in range(self.num_axial):
                for j in range(self.num_circum):
                    val = self.grid_data[i][j]
                    if val is None or (isinstance(val, float) and np.isnan(val)) or val <= 0:
                        thickness_array[i, j] = self.nominal_mm
                    else:
                        thickness_array[i, j] = val
                # Close the circle
                thickness_array[i, self.num_circum] = thickness_array[i, 0]
            
            # Calculate outer radius
            outer_radius = self.inner_radius_mm + thickness_array
            
            # Convert to Cartesian coordinates
            x = outer_radius * np.cos(theta_grid)
            y = outer_radius * np.sin(theta_grid)
            
            # Create structured grid
            grid = pv.StructuredGrid(z_grid, x, y)
            
            # Add data arrays
            grid.point_data['Wall Thickness (mm)'] = thickness_array.flatten()
            pct_array = (thickness_array / self.nominal_mm) * 100
            grid.point_data['% of Nominal'] = pct_array.flatten()
            
            # Store cell data for hover lookups
            self._cell_data = {
                'thickness': thickness_array,
                'percent': pct_array,
                'theta': theta,
                'z': z,
            }
            
            self._mesh = grid
            
            # Calculate base camera distance
            self._base_distance = max(self.total_length, self.inner_radius_mm * 4) * 2.5
            
            # Set initial camera focal point
            self.camera.focal_point = (self.total_length / 2, 0, 0)
            
            return grid
    
    def _calculate_camera_position(self) -> Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]:
        """Calculate camera position, focal point, and up vector from camera state."""
        # Convert angles to radians
        azimuth_rad = math.radians(self.camera.azimuth)
        elevation_rad = math.radians(self.camera.elevation)
        
        # Calculate distance from focal point
        dist = self._base_distance * self.camera.distance
        
        # Calculate camera position in spherical coordinates
        # Azimuth rotates around Z axis, elevation tilts up/down
        x = self.camera.focal_point[0] + dist * math.cos(elevation_rad) * math.cos(azimuth_rad)
        y = self.camera.focal_point[1] + dist * math.cos(elevation_rad) * math.sin(azimuth_rad)
        z = self.camera.focal_point[2] + dist * math.sin(elevation_rad)
        
        camera_pos = (x, y, z)
        focal_point = self.camera.focal_point
        up_vector = (0, 0, 1)  # Z-up
        
        return camera_pos, focal_point, up_vector
    
    def render_image(self, format: str = 'png', quality: int = 85, scale: float = 1.0) -> bytes:
        """
        Render the current view to an image.
        
        Args:
            format: Image format ('png' or 'jpeg')
            quality: JPEG quality (1-100), ignored for PNG
            scale: Scale factor for resolution (0.5 = half size, faster)
            
        Returns:
            Image bytes
        """
        import pyvista as pv
        
        mesh = self._create_mesh()
        
        # Apply scale to window size for faster rendering
        render_size = (int(self.window_size[0] * scale), int(self.window_size[1] * scale))
        
        # Create plotter
        plotter = pv.Plotter(off_screen=True, window_size=render_size)
        
        # Add mesh with thickness coloring
        plotter.add_mesh(
            mesh,
            scalars='Wall Thickness (mm)',
            cmap='RdYlGn',
            clim=[self.nominal_mm * 0.6, self.nominal_mm * 1.1],
            show_edges=False,
            lighting=True,
            smooth_shading=True,
            scalar_bar_args={
                'title': 'Thickness (mm)',
                'title_font_size': 12,
                'label_font_size': 10,
                'shadow': False,
                'n_labels': 5,
                'fmt': '%.1f',
                'vertical': True,
                'position_x': 0.88,
                'position_y': 0.25,
                'height': 0.5,
                'width': 0.06,
            }
        )
        
        # Set camera position
        camera_pos, focal_point, up_vector = self._calculate_camera_position()
        plotter.camera_position = [camera_pos, focal_point, up_vector]
        
        # Render to image
        plotter.show(auto_close=False)
        img_array = plotter.screenshot(return_img=True)
        plotter.close()
        
        # Convert to bytes
        from PIL import Image
        img = Image.fromarray(img_array)
        buffer = io.BytesIO()
        
        if format.lower() == 'jpeg':
            # Convert to RGB (JPEG doesn't support alpha)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            img.save(buffer, format='JPEG', quality=quality, optimize=True)
        else:
            img.save(buffer, format='PNG', optimize=True)
        
        return buffer.getvalue()
    
    def render_base64(self, format: str = 'jpeg', quality: int = 80, scale: float = 1.0) -> str:
        """Render image and return as base64 data URL."""
        img_bytes = self.render_image(format, quality, scale)
        b64 = base64.b64encode(img_bytes).decode('utf-8')
        mime = 'image/jpeg' if format.lower() == 'jpeg' else 'image/png'
        return f'data:{mime};base64,{b64}'
    
    def update_camera(
        self, 
        delta_azimuth: float = 0, 
        delta_elevation: float = 0,
        zoom_factor: float = 1.0,
        pan_x: float = 0,
        pan_y: float = 0,
        fast_render: bool = True  # Use lower quality for faster response
    ) -> str:
        """
        Update camera position and return new rendered image.
        
        Args:
            delta_azimuth: Change in azimuth angle (degrees)
            delta_elevation: Change in elevation angle (degrees)
            zoom_factor: Zoom multiplier (< 1 = zoom in, > 1 = zoom out)
            pan_x: Pan in X direction (relative to view)
            pan_y: Pan in Y direction (relative to view)
            fast_render: Use smaller size and JPEG for faster response
            
        Returns:
            Base64 encoded image
        """
        # Update azimuth (wrap around)
        self.camera.azimuth = (self.camera.azimuth + delta_azimuth) % 360
        
        # Update elevation (clamp to avoid gimbal lock)
        self.camera.elevation = max(-89, min(89, self.camera.elevation + delta_elevation))
        
        # Update distance (zoom) - allow much closer zoom (0.02 = very close)
        self.camera.distance = max(0.02, min(20.0, self.camera.distance * zoom_factor))
        
        # Handle panning (simplified - moves focal point)
        if pan_x != 0 or pan_y != 0:
            # Convert pan to world coordinates based on camera orientation
            scale = self._base_distance * self.camera.distance * 0.001
            azimuth_rad = math.radians(self.camera.azimuth)
            
            # Pan perpendicular to view direction
            dx = -pan_x * math.sin(azimuth_rad) * scale
            dy = pan_x * math.cos(azimuth_rad) * scale
            dz = pan_y * scale
            
            fx, fy, fz = self.camera.focal_point
            self.camera.focal_point = (fx + dx, fy + dy, fz + dz)
        
        # Use faster rendering during interaction
        if fast_render:
            return self.render_base64(format='jpeg', quality=60, scale=0.5)
        return self.render_base64(format='jpeg', quality=85, scale=1.0)
    
    def reset_camera(self) -> str:
        """Reset camera to default position."""
        self.camera = CameraState()
        self.camera.focal_point = (self.total_length / 2, 0, 0)
        return self.render_base64()
    
    def get_camera_state(self) -> dict:
        """Get current camera state."""
        return self.camera.to_dict()
    
    def set_camera_state(self, state: dict) -> str:
        """Set camera state and return new image."""
        self.camera = CameraState.from_dict(state)
        return self.render_base64()
    
    def get_point_info(self, screen_x: float, screen_y: float) -> Optional[dict]:
        """
        Get information about a point on the mesh given screen coordinates.
        This is a simplified approximation - full picking would require ray casting.
        
        For now, returns None as proper picking requires more complex implementation.
        """
        # TODO: Implement proper ray casting for point picking
        return None
    
    def get_statistics(self) -> dict:
        """Get statistics about the mesh data."""
        valid_values = []
        critical_count = 0
        warning_count = 0
        
        for i in range(self.num_axial):
            for j in range(self.num_circum):
                val = self.grid_data[i][j]
                if val is not None and not (isinstance(val, float) and np.isnan(val)) and val > 0:
                    valid_values.append(val)
                    pct = (val / self.nominal_mm) * 100
                    if pct < 70:
                        critical_count += 1
                    elif pct < 80:
                        warning_count += 1
        
        if not valid_values:
            return {'error': 'No valid data'}
        
        values = np.array(valid_values)
        
        return {
            'min': float(np.min(values)),
            'max': float(np.max(values)),
            'mean': float(np.mean(values)),
            'std': float(np.std(values)),
            'min_pct': float((np.min(values) / self.nominal_mm) * 100),
            'max_pct': float((np.max(values) / self.nominal_mm) * 100),
            'critical_count': critical_count,
            'warning_count': warning_count,
            'total_cells': self.num_axial * self.num_circum,
        }


# Global cache for visualizers (to avoid recreating mesh for each request)
_visualizer_cache: Dict[str, PyVistaSSRVisualizer] = {}
_cache_lock = Lock()


def register_visualizer(viewer_id: str, visualizer: PyVistaSSRVisualizer):
    """Register a visualizer instance for API access."""
    with _cache_lock:
        _visualizer_cache[viewer_id] = visualizer


def unregister_visualizer(viewer_id: str):
    """Unregister a visualizer when no longer needed."""
    with _cache_lock:
        _visualizer_cache.pop(viewer_id, None)


def get_visualizer_by_id(viewer_id: str) -> Optional[PyVistaSSRVisualizer]:
    """Get a registered visualizer by ID."""
    with _cache_lock:
        return _visualizer_cache.get(viewer_id)


def get_or_create_visualizer(
    cache_key: str,
    grid_data: List[List[float]], 
    nominal_mm: float,
    inner_radius_mm: float = 100.0,
    window_size: Tuple[int, int] = (1200, 800)
) -> PyVistaSSRVisualizer:
    """Get or create a visualizer with caching."""
    with _cache_lock:
        if cache_key not in _visualizer_cache:
            _visualizer_cache[cache_key] = PyVistaSSRVisualizer(
                grid_data, nominal_mm, inner_radius_mm, window_size
            )
        return _visualizer_cache[cache_key]


def clear_visualizer_cache(cache_key: Optional[str] = None):
    """Clear visualizer cache."""
    with _cache_lock:
        if cache_key:
            _visualizer_cache.pop(cache_key, None)
        else:
            _visualizer_cache.clear()


def create_ssr_viewer_html(viewer_id: str, initial_image: str, stats: dict) -> str:
    """
    Create HTML/JavaScript for the SSR viewer client.
    This handles mouse interactions and requests new images from the server.
    
    Args:
        viewer_id: Unique ID for this viewer instance
        initial_image: Base64 encoded initial image
        stats: Statistics about the data
        
    Returns:
        HTML string for the viewer
    """
    min_pct = stats.get('min_pct', 0)
    status_color = '#ef4444' if min_pct < 70 else '#f59e0b' if min_pct < 85 else '#22c55e'
    
    html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PyVista 3D Pipe Viewer</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #1a1a2e;
            color: white;
            overflow: hidden;
        }}
        #container {{
            width: 100vw;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        #toolbar {{
            background: linear-gradient(135deg, #16213e 0%, #1a1a2e 100%);
            padding: 12px 20px;
            display: flex;
            align-items: center;
            gap: 20px;
            border-bottom: 1px solid #333;
            flex-shrink: 0;
        }}
        #toolbar .title {{
            font-size: 16px;
            font-weight: 600;
            color: #e0e0e0;
        }}
        #toolbar .stats {{
            font-size: 13px;
            color: #888;
        }}
        #toolbar .status {{
            font-size: 13px;
            font-weight: 600;
            color: {status_color};
        }}
        .btn {{
            background: #2d3a4f;
            border: 1px solid #404040;
            color: white;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 13px;
            transition: all 0.2s;
        }}
        .btn:hover {{ background: #3d4a5f; }}
        .btn:active {{ transform: scale(0.98); }}
        #viewer {{
            flex: 1;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #0f0f1a;
        }}
        #image {{
            max-width: 100%;
            max-height: 100%;
            cursor: grab;
            user-select: none;
            -webkit-user-drag: none;
        }}
        #image.dragging {{ cursor: grabbing; }}
        #loading {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(0,0,0,0.8);
            padding: 20px 30px;
            border-radius: 10px;
            display: none;
            z-index: 100;
        }}
        #loading.active {{ display: flex; align-items: center; gap: 12px; }}
        .spinner {{
            width: 24px;
            height: 24px;
            border: 3px solid #333;
            border-top-color: #4a9eff;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }}
        @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
        #help {{
            position: absolute;
            bottom: 16px;
            left: 16px;
            background: rgba(0,0,0,0.7);
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 12px;
            color: #aaa;
            line-height: 1.6;
        }}
        #coordinates {{
            position: absolute;
            top: 16px;
            right: 16px;
            background: rgba(0,0,0,0.7);
            padding: 10px 14px;
            border-radius: 8px;
            font-size: 12px;
            color: #888;
            font-family: monospace;
        }}
    </style>
</head>
<body>
    <div id="container">
        <div id="toolbar">
            <span class="title">🔬 PyVista 3D Pipe Viewer</span>
            <span class="stats">
                Grid: {stats.get('total_cells', 0):,} cells | 
                Min: {stats.get('min', 0):.2f} mm | 
                Max: {stats.get('max', 0):.2f} mm
            </span>
            <span class="status">
                ! Min: {stats.get('min_pct', 0):.1f}%
                {f" | {stats.get('critical_count', 0)} critical" if stats.get('critical_count', 0) > 0 else ""}
            </span>
            <div style="flex:1"></div>
            <button class="btn" onclick="resetView()">🔄 Reset View</button>
            <button class="btn" onclick="zoomIn()">🔍+ Zoom In</button>
            <button class="btn" onclick="zoomOut()">🔍- Zoom Out</button>
        </div>
        <div id="viewer">
            <img id="image" src="{initial_image}" draggable="false" />
            <div id="loading">
                <div class="spinner"></div>
                <span>Rendering...</span>
            </div>
            <div id="help">
                <b>Controls:</b><br>
                🖱 Drag: Rotate view<br>
                ⚙ Scroll: Zoom in/out<br>
                Shift+Drag: Pan
            </div>
            <div id="coordinates">
                Azimuth: <span id="azimuth">45</span>° | 
                Elevation: <span id="elevation">30</span>° | 
                Zoom: <span id="zoom">100</span>%
            </div>
        </div>
    </div>

    <script>
        const viewerId = '{viewer_id}';
        const img = document.getElementById('image');
        const loading = document.getElementById('loading');
        
        let isDragging = false;
        let lastX = 0, lastY = 0;
        let isShiftHeld = false;
        let pendingUpdate = null;
        let updateTimeout = null;
        
        // Camera state (mirror of server state)
        let camera = {{
            azimuth: 45,
            elevation: 30,
            distance: 1.0
        }};
        
        function updateCoordinates() {{
            document.getElementById('azimuth').textContent = camera.azimuth.toFixed(0);
            document.getElementById('elevation').textContent = camera.elevation.toFixed(0);
            document.getElementById('zoom').textContent = (100 / camera.distance).toFixed(0);
        }}
        
        function showLoading() {{
            loading.classList.add('active');
        }}
        
        function hideLoading() {{
            loading.classList.remove('active');
        }}
        
        async function sendCameraUpdate(params) {{
            // Debounce rapid updates
            if (updateTimeout) {{
                clearTimeout(updateTimeout);
                pendingUpdate = params;
            }}
            
            updateTimeout = setTimeout(async () => {{
                const p = pendingUpdate || params;
                pendingUpdate = null;
                
                showLoading();
                try {{
                    const response = await fetch('/api/pyvista-ssr/update', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            viewer_id: viewerId,
                            ...p
                        }})
                    }});
                    
                    if (response.ok) {{
                        const data = await response.json();
                        img.src = data.image;
                        if (data.camera) {{
                            camera = data.camera;
                            updateCoordinates();
                        }}
                    }}
                }} catch (err) {{
                    console.error('Update error:', err);
                }} finally {{
                    hideLoading();
                }}
            }}, 50);  // 50ms debounce
        }}
        
        // Mouse drag for rotation
        img.addEventListener('mousedown', (e) => {{
            isDragging = true;
            lastX = e.clientX;
            lastY = e.clientY;
            img.classList.add('dragging');
            e.preventDefault();
        }});
        
        document.addEventListener('mousemove', (e) => {{
            if (!isDragging) return;
            
            const dx = e.clientX - lastX;
            const dy = e.clientY - lastY;
            lastX = e.clientX;
            lastY = e.clientY;
            
            if (isShiftHeld) {{
                // Pan
                sendCameraUpdate({{ pan_x: dx, pan_y: dy }});
            }} else {{
                // Rotate
                const sensitivity = 0.5;
                camera.azimuth = (camera.azimuth - dx * sensitivity) % 360;
                camera.elevation = Math.max(-89, Math.min(89, camera.elevation + dy * sensitivity));
                updateCoordinates();
                sendCameraUpdate({{ 
                    delta_azimuth: -dx * sensitivity, 
                    delta_elevation: dy * sensitivity 
                }});
            }}
        }});
        
        document.addEventListener('mouseup', () => {{
            isDragging = false;
            img.classList.remove('dragging');
        }});
        
        // Keyboard for shift
        document.addEventListener('keydown', (e) => {{
            if (e.key === 'Shift') isShiftHeld = true;
        }});
        document.addEventListener('keyup', (e) => {{
            if (e.key === 'Shift') isShiftHeld = false;
        }});
        
        // Scroll for zoom
        img.addEventListener('wheel', (e) => {{
            e.preventDefault();
            const zoomFactor = e.deltaY > 0 ? 1.1 : 0.9;
            camera.distance = Math.max(0.1, Math.min(10, camera.distance * zoomFactor));
            updateCoordinates();
            sendCameraUpdate({{ zoom_factor: zoomFactor }});
        }});
        
        // Button handlers
        async function resetView() {{
            showLoading();
            try {{
                const response = await fetch('/api/pyvista-ssr/reset', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ viewer_id: viewerId }})
                }});
                if (response.ok) {{
                    const data = await response.json();
                    img.src = data.image;
                    camera = {{ azimuth: 45, elevation: 30, distance: 1.0 }};
                    updateCoordinates();
                }}
            }} catch (err) {{
                console.error('Reset error:', err);
            }} finally {{
                hideLoading();
            }}
        }}
        
        function zoomIn() {{
            camera.distance = Math.max(0.1, camera.distance * 0.8);
            updateCoordinates();
            sendCameraUpdate({{ zoom_factor: 0.8 }});
        }}
        
        function zoomOut() {{
            camera.distance = Math.min(10, camera.distance * 1.2);
            updateCoordinates();
            sendCameraUpdate({{ zoom_factor: 1.2 }});
        }}
        
        // Initial state
        updateCoordinates();
    </script>
</body>
</html>'''
    
    return html


def create_ssr_viewer_dialog_content(viewer_id: str, initial_image: str, stats: dict) -> str:
    """
    Create HTML content for embedding in a NiceGUI dialog.
    Returns just the JavaScript and image without full HTML wrapper.
    """
    min_pct = stats.get('min_pct', 0)
    
    # Simplified content for NiceGUI embedding
    return f'''
    <div id="pyvista-viewer-{viewer_id}" style="width: 100%; height: 100%; position: relative; background: #1a1a2e;">
        <img id="pv-img-{viewer_id}" 
             src="{initial_image}" 
             style="max-width: 100%; max-height: 100%; cursor: grab; user-select: none;"
             draggable="false" />
        <div id="pv-loading-{viewer_id}" 
             style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
                    background: rgba(0,0,0,0.8); padding: 15px 25px; border-radius: 8px;
                    display: none; color: white; font-size: 14px;">
            Rendering...
        </div>
    </div>
    <script>
    (function() {{
        const vid = '{viewer_id}';
        const img = document.getElementById('pv-img-' + vid);
        const loading = document.getElementById('pv-loading-' + vid);
        
        let dragging = false, lx = 0, ly = 0, shift = false;
        let timeout = null, pending = null;
        
        async function update(p) {{
            if (timeout) {{ clearTimeout(timeout); pending = p; }}
            timeout = setTimeout(async () => {{
                const params = pending || p;
                pending = null;
                loading.style.display = 'block';
                try {{
                    const r = await fetch('/api/pyvista-ssr/update', {{
                        method: 'POST',
                        headers: {{'Content-Type': 'application/json'}},
                        body: JSON.stringify({{ viewer_id: vid, ...params }})
                    }});
                    if (r.ok) {{
                        const d = await r.json();
                        img.src = d.image;
                    }}
                }} catch(e) {{ console.error(e); }}
                loading.style.display = 'none';
            }}, 50);
        }}
        
        img.onmousedown = e => {{ dragging = true; lx = e.clientX; ly = e.clientY; e.preventDefault(); }};
        document.addEventListener('mousemove', e => {{
            if (!dragging) return;
            const dx = e.clientX - lx, dy = e.clientY - ly;
            lx = e.clientX; ly = e.clientY;
            if (shift) update({{ pan_x: dx, pan_y: dy }});
            else update({{ delta_azimuth: -dx * 0.5, delta_elevation: dy * 0.5 }});
        }});
        document.addEventListener('mouseup', () => dragging = false);
        document.addEventListener('keydown', e => {{ if (e.key === 'Shift') shift = true; }});
        document.addEventListener('keyup', e => {{ if (e.key === 'Shift') shift = false; }});
        img.onwheel = e => {{ e.preventDefault(); update({{ zoom_factor: e.deltaY > 0 ? 1.1 : 0.9 }}); }};
    }})();
    </script>
    '''