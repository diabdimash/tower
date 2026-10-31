# app/screens/fatigue/single/state.py
"""
State management for single fatigue analysis screen.

Works with new 3-table architecture:
- FatigueSession: all inputs (mutable)
- FatigueAnalysis: calculation snapshot (immutable)
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Set
from datetime import datetime

from app.services.fatigue.fatigue_service import FatigueSession, FatigueAnalysis, SessionWithAnalysis
from app.services.fatigue.types import FatigueHistogram


@dataclass
class FatigueSingleState:
    """
    UI state for single fatigue analysis screen.
    
    Separates:
    - session: Current editable inputs
    - analysis: Latest calculation results (may be stale)
    - UI state: Components, dirty tracking, etc.
    """
    
    # =======================================================================
    # DATA STATE
    # =======================================================================
    
    # Core data
    session: Optional[FatigueSession] = None
    analysis: Optional[FatigueAnalysis] = None
    
    # Histogram (loaded separately)
    histogram: Optional[FatigueHistogram] = None
    histogram_path: Optional[str] = None
    histogram_valid: bool = False
    histogram_error: Optional[str] = None
    
    # =======================================================================
    # UI STATE
    # =======================================================================
    
    # Component references
    components: Dict[str, Any] = field(default_factory=dict)
    
    # Panel expansion state
    expanded_panels: Dict[str, bool] = field(default_factory=lambda: {
        'geometry': False,
        'material': False,
        'crack': True,
        'environment': False,
        'scf': False,
        'control': False,
    })
    
    # =======================================================================
    # DIRTY TRACKING
    # =======================================================================
    
    _dirty_fields: Set[str] = field(default_factory=set)
    
    # Save status
    save_status: str = 'idle'  # 'idle', 'saving', 'saved', 'error'
    save_error: Optional[str] = None
    last_saved_at: Optional[str] = None
    
    # =======================================================================
    # CALCULATION STATE
    # =======================================================================
    
    is_calculating: bool = False
    calc_progress: float = 0.0
    calc_message: str = ''
    _inputs_changed_since_calc: bool = False
    # =======================================================================
    # CONVENIENCE PROPERTIES
    # =======================================================================
    
    @property
    def session_id(self) -> Optional[str]:
        return self.session.id if self.session else None
    
    @property
    def session_name(self) -> str:
        return self.session.name if self.session else 'Untitled'
    
    @property
    def has_result(self) -> bool:
        return self.analysis is not None
    
    @property
    def result(self) -> Optional[FatigueAnalysis]:
        return self.analysis
    

    @property
    def status_text(self) -> str:
        """Status text for toolbar display."""
        if self.is_calculating:
            return self.calc_message or 'Running'
        if self.has_result:
            if self.needs_recalc:
                return 'Needs Recalc'
            return 'Complete'
        return 'Pending'
    
    @property
    def status_color(self) -> str:
        """Status color for toolbar display."""
        if self.is_calculating:
            return 'blue'
        if self.has_result:
            if self.needs_recalc:
                return 'orange'
            return 'green'
        return 'grey'
    
    @property
    def progress(self) -> float:
        """Progress value (0-1) for toolbar display."""
        return self.calc_progress
    
    @property
    def needs_recalc(self) -> bool:
        """Check if inputs changed since last calculation."""
        if self.analysis is None:
            return True
        if self.session is None:
            return False
        if self._inputs_changed_since_calc:
            return True
        return self.session.inputs_hash != self.analysis.inputs_hash
    
    @property
    def can_calculate(self) -> bool:
        """Check if calculation is possible."""
        return (
            self.session is not None
            and self.histogram_valid
            and not self.is_calculating
        )
    
    @property
    def is_dirty(self) -> bool:
        return len(self._dirty_fields) > 0
    
    @property
    def dirty_fields(self) -> Set[str]:
        return self._dirty_fields.copy()
    
    # =======================================================================
    # METHODS
    # =======================================================================
    
    def hydrate(self, data: SessionWithAnalysis) -> None:
        """Hydrate state from service data."""
        self.session = data.session
        self.analysis = data.analysis
        self._dirty_fields.clear()
        self._inputs_changed_since_calc = False
        # Set histogram path from session
        if self.session and self.session.histogram_dataset_id:
            self.histogram_path = self.session.histogram_dataset_id
    
    def mark_dirty(self, field: str = 'session') -> None:
        """Mark that changes need saving."""
        self._dirty_fields.add(field)
    
    def clear_dirty(self) -> None:
        """Clear dirty state after save."""
        self._dirty_fields.clear()
    
    def start_calculation(self) -> None:
        """Mark calculation as started."""
        self.is_calculating = True
        self.calc_progress = 0.0
        self.calc_message = 'Starting...'
    
    def update_progress(self, progress: float, message: str) -> None:
        """Update calculation progress."""
        self.calc_progress = progress
        self.calc_message = message
    
    def finish_calculation(self) -> None:
        """Mark calculation as finished."""
        self.is_calculating = False
        self.calc_progress = 1.0
        self.calc_message = 'Complete'
    
    def set_analysis(self, analysis: FatigueAnalysis) -> None:
        """Set analysis result."""
        self.analysis = analysis
        self._inputs_changed_since_calc = False
        # Update session's last_analysis_id
        if self.session:
            self.session.last_analysis_id = analysis.id
            self.session.inputs_hash = analysis.inputs_hash
    
    def set_error(self, error: str) -> None:
        """Set calculation error."""
        self.calc_message = f'Error: {error}'
    
    # =======================================================================
    # SESSION FIELD UPDATES
    # =======================================================================
    
    def update_field(self, field: str, value: Any) -> Dict[str, Any]:
        """
        Update a session field and return changes dict for service.
        
        Returns dict of {field: value} for service.update_session()
        """
        if self.session is None:
            return {}
        
        # Update local state
        if hasattr(self.session, field):
            setattr(self.session, field, value)
        
        self.mark_dirty()
        self._inputs_changed_since_calc = True
        return {field: value}
    
    def update_fields(self, **kwargs) -> Dict[str, Any]:
        """Update multiple fields at once."""
        if self.session is None:
            return {}
        
        for field, value in kwargs.items():
            if hasattr(self.session, field):
                setattr(self.session, field, value)
        
        self.mark_dirty()
        self._inputs_changed_since_calc = True
        return kwargs
    
    # =======================================================================
    # HISTORY DATA (for charts)
    # =======================================================================
    
    def get_history(self) -> Dict[str, list]:
        """Get history data for charts."""
        if self.analysis is None:
            return {}
        return self.analysis.get_history()
