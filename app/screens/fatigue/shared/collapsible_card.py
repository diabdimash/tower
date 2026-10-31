# app/screens/fatigue/shared/collapsible_card.py
"""Collapsible card component for input panels."""

from nicegui import ui
from typing import Optional, Callable


class CollapsibleCard:
    """
    A card that can expand/collapse, styled to match batch mode.
    """
    
    def __init__(
        self,
        title: str,
        icon: Optional[str] = None,
        expanded: bool = True,
        badge: Optional[str] = None,
        on_toggle: Optional[Callable[[bool], None]] = None,
    ):
        self.title = title
        self.icon = icon
        self._expanded = expanded
        self.badge = badge
        self.on_toggle = on_toggle
        
        self._container: Optional[ui.card] = None
        self._content: Optional[ui.column] = None
        self._chevron: Optional[ui.icon] = None
        self._badge_label: Optional[ui.label] = None
        self._divider = None
    
    def __enter__(self):
        # Main card - shadowless with border
        self._container = ui.card().classes(
            'w-full bg-white rounded-lg border border-gray-200'
        ).props('flat bordered')
        self._container.__enter__()
        
        # Header row
        with ui.row().classes(
            'w-full items-center justify-between cursor-pointer select-none hover:bg-gray-50 flex-nowrap'
        ).style('padding: 10px 14px;').on('click', self._toggle):
            
            # Left: icon + title + badge
            with ui.row().classes('items-center gap-2 min-w-0 flex-1 flex-nowrap'):
                if self.icon:
                    ui.icon(self.icon, size='xs').classes('text-gray-500 flex-shrink-0')
                
                # ADD whitespace-nowrap to prevent title wrapping
                ui.label(self.title).classes('text-sm font-semibold text-gray-700 whitespace-nowrap')
                
                # Smaller badge - px-1.5 instead of px-2, text-[10px] instead of text-xs
                if self.badge:
                    self._badge_label = ui.label(self.badge).classes(
                        'text-[10px] px-1.5 py-0.5 rounded-full bg-blue-50 text-blue-600 font-medium flex-shrink-0'
                    )
            
            # Right: chevron
            self._chevron = ui.icon(
                'expand_less' if self._expanded else 'expand_more',
                size='xs'
            ).classes('text-gray-400 flex-shrink-0')
        
        # Divider
        self._divider = ui.element('div').classes('w-full h-px bg-gray-100')
        self._divider.set_visibility(self._expanded)
        
        # Content area - tighter padding
        self._content = ui.column().classes('w-full gap-3').style('padding: 5px 5px;')
        self._content.set_visibility(self._expanded)
        self._content.__enter__()
        
        return self
    
    def __exit__(self, *args):
        self._content.__exit__(*args)
        self._container.__exit__(*args)
    
    def _toggle(self):
        """Toggle expanded state."""
        self._expanded = not self._expanded
        self._content.set_visibility(self._expanded)
        self._divider.set_visibility(self._expanded)
        self._chevron._props['name'] = 'expand_less' if self._expanded else 'expand_more'
        self._chevron.update()
        
        if self.on_toggle:
            self.on_toggle(self._expanded)
    
    def expand(self):
        if not self._expanded:
            self._toggle()
    
    def collapse(self):
        if self._expanded:
            self._toggle()
    
    def set_badge(self, text: str):
        """Update the badge text."""
        if self._badge_label:
            self._badge_label.text = text
    
    @property
    def expanded(self) -> bool:
        return self._expanded