# # app/screens/fatigue/__init__.py
# """Fatigue fracture mechanics analysis screens."""

# from .single.screen import fatigue_single_screen
# from .batch.screen import fatigue_batch_screen

# __all__ = [
#     'fatigue_single_screen',
#     'fatigue_batch_screen',
# ]

# app/screens/fatigue/__init__.py
"""Fatigue fracture mechanics analysis screens."""

# Don't import screens at module level to avoid circular imports
# Screens are imported on-demand in register_screens()

__all__ = [
    'fatigue_single_screen',
    'fatigue_batch_screen',
]

# Lazy imports
def fatigue_single_screen(ctx, session_id=None):
    from .single.screen import fatigue_single_screen as _screen
    return _screen(ctx, session_id)

def fatigue_batch_screen(ctx, batch_id=None):
    from .batch.screen import fatigue_batch_screen as _screen
    return _screen(ctx, batch_id)