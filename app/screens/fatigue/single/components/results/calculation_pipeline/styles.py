# """
# Styles and colors for the flowchart.
# """

# # Colors
# BLUE = '#3b82f6'
# PURPLE = '#8b5cf6'
# CYAN = '#06b6d4'
# AMBER = '#f59e0b'
# GREEN = '#22c55e'
# RED = '#ef4444'
# GRAY = '#94a3b8'


# def get_head_html() -> str:
#     """CSS for semantic zoom container."""
#     return '''
#     <style>
#     .sz-wrap {
#         position: relative;
#         width: 100%;
#         height: 100%;
#         overflow: hidden;
#         background: #f8fafc;
#     }
#     .sz-svg {
#         width: 100%;
#         height: 100%;
#         cursor: grab;
#     }
#     .sz-svg:active { cursor: grabbing; }
    
#     /* Zoom layers */
#     .zoom-1-only { opacity: 1; transition: opacity 0.3s ease; }
#     .zoom-2 { opacity: 0; transition: opacity 0.3s ease; pointer-events: none; }
#     .sz-svg.detail-1 .zoom-2 { opacity: 1; pointer-events: auto; }
#     .sz-svg.detail-1 .zoom-1-only { opacity: 0; pointer-events: none; }
    
#     /* Controls */
#     .sz-ctrl {
#         position: absolute;
#         bottom: 20px;
#         right: 20px;
#         display: flex;
#         gap: 8px;
#         align-items: center;
#         background: white;
#         padding: 8px 12px;
#         border-radius: 8px;
#         box-shadow: 0 2px 8px rgba(0,0,0,0.1);
#     }
#     .sz-btn {
#         width: 32px;
#         height: 32px;
#         border: 1px solid #e2e8f0;
#         border-radius: 6px;
#         background: white;
#         cursor: pointer;
#         font-size: 16px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#     }
#     .sz-btn:hover { background: #f8fafc; }
#     .sz-level {
#         font-size: 13px;
#         font-weight: 600;
#         color: #475569;
#         min-width: 45px;
#         text-align: center;
#     }
#     .sz-hint {
#         font-size: 11px;
#         color: #94a3b8;
#         margin-left: 8px;
#     }
#     </style>
#     '''


# def get_panzoom_init_js(initial_zoom: float = 0.6) -> str:
#     """JavaScript to initialize panzoom."""
#     return f'''
#     (function() {{
#         const svg = document.querySelector('.sz-svg svg');
#         if (!svg) return;
        
#         let zoom = {initial_zoom};
#         let pan = {{ x: 0, y: 0 }};
#         let dragging = false;
#         let start = {{ x: 0, y: 0 }};
        
#         function updateTransform() {{
#             svg.style.transform = `translate(${{pan.x}}px, ${{pan.y}}px) scale(${{zoom}})`;
#             svg.style.transformOrigin = 'top left';
            
#             const level = document.getElementById('sz-level');
#             const hint = document.getElementById('sz-hint');
#             if (level) level.textContent = Math.round(zoom * 100) + '%';
            
#             // Toggle detail class at 120%
#             const container = svg.closest('.sz-svg');
#             if (container) {{
#                 container.classList.toggle('detail-1', zoom >= 1.2);
#             }}
            
#             if (hint) {{
#                 hint.textContent = zoom >= 1.2 ? 'Detailed view' : 'Zoom in for details';
#             }}
#         }}
        
#         updateTransform();
        
#         // Zoom buttons
#         document.getElementById('sz-in')?.addEventListener('click', () => {{
#             zoom = Math.min(3, zoom * 1.2);
#             updateTransform();
#         }});
        
#         document.getElementById('sz-out')?.addEventListener('click', () => {{
#             zoom = Math.max(0.3, zoom / 1.2);
#             updateTransform();
#         }});
        
#         document.getElementById('sz-reset')?.addEventListener('click', () => {{
#             zoom = {initial_zoom};
#             pan = {{ x: 0, y: 0 }};
#             updateTransform();
#         }});
        
#         // Mouse wheel zoom
#         svg.parentElement?.addEventListener('wheel', (e) => {{
#             e.preventDefault();
#             const delta = e.deltaY > 0 ? 0.9 : 1.1;
#             zoom = Math.max(0.3, Math.min(3, zoom * delta));
#             updateTransform();
#         }});
        
#         // Pan
#         svg.parentElement?.addEventListener('mousedown', (e) => {{
#             dragging = true;
#             start = {{ x: e.clientX - pan.x, y: e.clientY - pan.y }};
#         }});
        
#         window.addEventListener('mousemove', (e) => {{
#             if (!dragging) return;
#             pan = {{ x: e.clientX - start.x, y: e.clientY - start.y }};
#             updateTransform();
#         }});
        
#         window.addEventListener('mouseup', () => {{ dragging = false; }});
#     }})();
#     '''







"""
Semantic Zoom Styles and JavaScript.

CSS classes for zoom-level visibility:
- .zoom-1: Always visible
- .zoom-1-only: Only at <120% (fades out when zoomed)
- .zoom-2: Appears at 120%+
- .zoom-2-only: Only at 120-180%
- .zoom-3: Appears at 180%+

JavaScript handles:
- Panzoom initialization
- Zoom level detection
- Dynamic class application
- Control button handlers
"""

# ===========================================================================
# ZOOM CONTROL PANEL - ADJUST THESE VALUES
# ===========================================================================

INITIAL_ZOOM = 0.5          # Starting zoom level (0.6 = 60%)
Z1_THRESHOLD = 130          # Zoom % where Z1 replaces Z0
Z2_THRESHOLD = 180          # Zoom % where Z2 appears (if used)

INITIAL_PAN_X = 500           # Initial horizontal offset
INITIAL_PAN_Y = 50           # Initial vertical offset

MIN_ZOOM = 0.3              # Minimum zoom (30%)
MAX_ZOOM = 6.0              # Maximum zoom (600%)

ZOOM_SPEED = 0.12

# Color palette
COLORS = {
    'blue': '#3b82f6',
    'purple': '#8b5cf6',
    'cyan': '#06b6d4',
    'amber': '#f59e0b',
    'green': '#22c55e',
    'red': '#ef4444',
    'gray': '#64748b',
    'orange': '#ea580c',
}

# Shorthand for SVG
BLUE = COLORS['blue']
PURPLE = COLORS['purple']
CYAN = COLORS['cyan']
AMBER = COLORS['amber']
GREEN = COLORS['green']
RED = COLORS['red']
GRAY = COLORS['gray']
ORANGE = COLORS['orange']


CSS_STYLES = '''
<style>
    .sz-wrap {
        width: 100%;
        height: 100%;
        overflow: hidden;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        position: relative;
    }
    .sz-svg { transform-origin: 0 0; }
    .sz-ctrl {
        position: absolute;
        bottom: 12px;
        right: 12px;
        display: flex;
        gap: 4px;
        background: white;
        padding: 8px 12px;
        border-radius: 8px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.15);
        z-index: 100;
        align-items: center;
    }
    .sz-btn {
        width: 32px;
        height: 32px;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        background: white;
        cursor: pointer;
        font-size: 18px;
        color: #64748b;
    }
    .sz-btn:hover { background: #f1f5f9; }
    .sz-level {
        font-size: 13px;
        color: #334155;
        font-weight: 600;
        min-width: 50px;
        text-align: center;
    }
    .sz-hint {
        font-size: 11px;
        color: #94a3b8;
        margin-left: 8px;
    }
    
    /* Semantic zoom layers */
    .zoom-1 { opacity: 1; }
    .zoom-1-only { opacity: 1; transition: opacity 0.3s; }
    .zoom-2 { opacity: 0; transition: opacity 0.3s; }
    .zoom-3 { opacity: 0; transition: opacity 0.3s; }
    
    .sz-svg.detail-1 .zoom-2 { opacity: 1; }
    .sz-svg.detail-1 .zoom-1-only { opacity: 0; }
    
    .sz-svg.detail-2 .zoom-2 { opacity: 1; }
    .sz-svg.detail-2 .zoom-3 { opacity: 1; }
    .sz-svg.detail-2 .zoom-1-only { opacity: 0; }
    .sz-svg.detail-2 .zoom-2-only { opacity: 0; }
    
    /* Tooltip styles */
    .tooltip-trigger {
        cursor: help;
    }
    .tooltip-trigger:hover .tooltip-bg {
        fill: #cbd5e1;
    }
    .sz-tooltip {
        position: absolute;
        max-width: 280px;
        padding: 10px 14px;
        background: #1e293b;
        color: white;
        font-size: 12px;
        line-height: 1.5;
        border-radius: 8px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.25);
        z-index: 1000;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.2s;
    }
    .sz-tooltip.visible {
        opacity: 1;
    }
    .sz-tooltip::before {
        content: '';
        position: absolute;
        top: -6px;
        left: 20px;
        border-left: 6px solid transparent;
        border-right: 6px solid transparent;
        border-bottom: 6px solid #1e293b;
    }
</style>
'''

PANZOOM_SCRIPT = '<script src="https://unpkg.com/panzoom@9.4.3/dist/panzoom.min.js"></script>'


def get_panzoom_init_js() -> str:
    """
    Generate JavaScript for panzoom initialization.
    
    Args:
        initial_zoom: Initial zoom level (1.0 = 100%)
    
    Returns:
        JavaScript code string
    """
    return f'''
    setTimeout(() => {{
        const svg = document.querySelector('.sz-svg');
        if (!svg || typeof panzoom === 'undefined') return;
        
        const pz = panzoom(svg, {{
            maxZoom: {MAX_ZOOM},
            minZoom: {MIN_ZOOM},
            initialZoom: {INITIAL_ZOOM},
            zoomSpeed: {ZOOM_SPEED},
            bounds: true,
            boundsPadding: 0.1
        }});
        
        pz.moveTo({INITIAL_PAN_X}, {INITIAL_PAN_Y});

        const updateZoom = () => {{
            const scale = pz.getTransform().scale;
            const pct = Math.round(scale * 100);
            document.getElementById('sz-level').textContent = pct + '%';
            
            // Update hint
            const hint = document.getElementById('sz-hint');
            if (pct < 100) {{
                hint.textContent = 'Zoom in for details';
            }} else if (pct < 150) {{
                hint.textContent = 'Zoom more for full detail';
            }} else {{
                hint.textContent = 'Full detail view';
            }}
            
            // Update semantic zoom classes
            svg.classList.remove('detail-1', 'detail-2');
            if (pct >= {Z2_THRESHOLD}) {{
                svg.classList.add('detail-2');
            }} else if (pct >= {Z1_THRESHOLD}) {{
                svg.classList.add('detail-1');
            }}
        }};
        
        pz.on('zoom', updateZoom);
        updateZoom();
        
        document.getElementById('sz-in')?.addEventListener('click', () => pz.zoomIn());
        document.getElementById('sz-out')?.addEventListener('click', () => pz.zoomOut());
        document.getElementById('sz-reset')?.addEventListener('click', () => {{
            pz.moveTo(0, 0);
            pz.zoomAbs(0, 0, {INITIAL_ZOOM});
        }});
        
        // Tooltip handling
        const tooltip = document.createElement('div');
        tooltip.className = 'sz-tooltip';
        document.querySelector('.sz-wrap').appendChild(tooltip);
        
        document.querySelectorAll('.tooltip-trigger').forEach(el => {{
            el.addEventListener('mouseenter', (e) => {{
                let text = el.getAttribute('data-tooltip');
                if (!text) return;
                
                // Handle newlines
                text = text.replace(/\\n/g, '<br>').replace(/&#10;/g, '<br>');
                tooltip.innerHTML = text;
                tooltip.classList.add('visible');
                
                const rect = el.getBoundingClientRect();
                const wrapRect = document.querySelector('.sz-wrap').getBoundingClientRect();
                tooltip.style.left = (rect.left - wrapRect.left + rect.width/2 - 20) + 'px';
                tooltip.style.top = (rect.bottom - wrapRect.top + 10) + 'px';
            }});
            
            el.addEventListener('mouseleave', () => {{
                tooltip.classList.remove('visible');
            }});
        }});
    }}, 300);
    '''


def get_head_html() -> str:
    """Get combined CSS and script tags for <head>."""
    return PANZOOM_SCRIPT + CSS_STYLES