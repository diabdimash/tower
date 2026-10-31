"""
Corrosion Session Manager Package.

A refactored, well-organized session manager with:
- Async loading for instant page render
- Skeleton loading states
- Modular components
- Clean separation of concerns

Usage:
    from app.screens.corrosion.session_manager import corrosion_session_manager
    
    corrosion_session_manager(ctx, initial_tab='sessions')
"""

from .screen import corrosion_session_manager

__all__ = ['corrosion_session_manager']