# app/services/special/pyvista_ssr_api.py
"""
API routes for PyVista Server-Side Rendering.
These endpoints handle camera updates and re-renders.
"""

from typing import Dict, Any
import json


# Store active visualizers by viewer_id
_active_visualizers: Dict[str, Any] = {}

# Track if routes have been setup
_routes_setup = False


def register_visualizer(viewer_id: str, visualizer):
    """Register a visualizer instance for API access."""
    _active_visualizers[viewer_id] = visualizer


def unregister_visualizer(viewer_id: str):
    """Unregister a visualizer when no longer needed."""
    _active_visualizers.pop(viewer_id, None)


def get_visualizer(viewer_id: str):
    """Get a registered visualizer."""
    return _active_visualizers.get(viewer_id)


def handle_camera_update(request_data: dict) -> dict:
    """
    Handle camera update request.
    
    Args:
        request_data: Dict with viewer_id and camera update params
        
    Returns:
        Dict with new image and camera state
    """
    viewer_id = request_data.get('viewer_id')
    if not viewer_id:
        return {'error': 'Missing viewer_id'}
    
    visualizer = get_visualizer(viewer_id)
    if not visualizer:
        return {'error': 'Viewer not found'}
    
    try:
        # Extract update parameters
        delta_azimuth = request_data.get('delta_azimuth', 0)
        delta_elevation = request_data.get('delta_elevation', 0)
        zoom_factor = request_data.get('zoom_factor', 1.0)
        pan_x = request_data.get('pan_x', 0)
        pan_y = request_data.get('pan_y', 0)
        
        # Update camera and render
        image = visualizer.update_camera(
            delta_azimuth=delta_azimuth,
            delta_elevation=delta_elevation,
            zoom_factor=zoom_factor,
            pan_x=pan_x,
            pan_y=pan_y
        )
        
        return {
            'image': image,
            'camera': visualizer.get_camera_state()
        }
    except Exception as e:
        return {'error': str(e)}


def handle_camera_reset(request_data: dict) -> dict:
    """
    Handle camera reset request.
    """
    viewer_id = request_data.get('viewer_id')
    if not viewer_id:
        return {'error': 'Missing viewer_id'}
    
    visualizer = get_visualizer(viewer_id)
    if not visualizer:
        return {'error': 'Viewer not found'}
    
    try:
        image = visualizer.reset_camera()
        return {
            'image': image,
            'camera': visualizer.get_camera_state()
        }
    except Exception as e:
        return {'error': str(e)}


def setup_nicegui_routes(app):
    """
    Setup FastAPI routes for PyVista SSR within NiceGUI app.
    
    Call this during app startup, e.g.:
        from nicegui import app
        setup_nicegui_routes(app)
    """
    global _routes_setup
    
    # Prevent duplicate registration
    if _routes_setup:
        return
    
    from fastapi import Request
    from fastapi.responses import JSONResponse
    
    @app.post('/api/pyvista-ssr/update')
    async def pyvista_update(request: Request):
        try:
            data = await request.json()
            result = handle_camera_update(data)
            return JSONResponse(result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JSONResponse({'error': str(e)}, status_code=500)
    
    @app.post('/api/pyvista-ssr/reset')
    async def pyvista_reset(request: Request):
        try:
            data = await request.json()
            result = handle_camera_reset(data)
            return JSONResponse(result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JSONResponse({'error': str(e)}, status_code=500)
    
    _routes_setup = True
    print("PyVista SSR API routes registered")