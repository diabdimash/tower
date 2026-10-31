# # app/screens/fatigue/single/state.py
# """State management for single fatigue analysis screen."""

# from dataclasses import dataclass, field
# from typing import Optional, Dict, Any, Set, List
# from enum import Enum

# from app.services.fatigue.types import (
#     FatigueSessionConfig, JointDefinition, FatigueHistogram,
#     ResultWithHistory, ResultHistory, JointWithResult, FullSessionData,
#     InitialCrack, WeldType, CrackLocation, Zone
# )


# class AnalysisStatus(Enum):
#     """Current analysis status."""
#     IDLE = 'idle'
#     READY = 'ready'
#     CALCULATING = 'calculating'
#     COMPLETE = 'complete'
#     ERROR = 'error'


# @dataclass
# class FatigueSingleState:
#     """
#     State container for single fatigue analysis screen.
    
#     Supports:
#     - Dirty tracking for auto-save
#     - Hydration from database
#     - Result persistence
#     """
    
#     # =======================================================================
#     # SESSION & JOINT IDENTIFICATION
#     # =======================================================================
    
#     session_id: Optional[str] = None
#     session_name: str = "Fatigue Analysis"
    
#     # Current joint being analyzed
#     joint_db_id: Optional[str] = None
#     joint: Optional[JointDefinition] = None
    
#     # =======================================================================
#     # CONFIGURATION
#     # =======================================================================
    
#     config: Optional[FatigueSessionConfig] = None
    
#     # Histogram
#     histogram_path: Optional[str] = None
#     histogram: Optional[FatigueHistogram] = None
#     histogram_valid: bool = False
#     histogram_error: Optional[str] = None
    
#     # =======================================================================
#     # RESULTS
#     # =======================================================================
    
#     result: Optional[ResultWithHistory] = None
#     has_result: bool = False
    
#     # =======================================================================
#     # UI STATE
#     # =======================================================================
    
#     status: AnalysisStatus = AnalysisStatus.IDLE
#     is_calculating: bool = False
#     progress: float = 0.0
#     progress_message: str = ""
#     last_error: Optional[str] = None
    
#     # Component references for updates
#     components: Dict[str, Any] = field(default_factory=dict)
    
#     expanded_panels: Dict[str, bool] = field(default_factory=lambda: {
#         'geometry': True,
#         'material': True,
#         'crack': True,
#         'environment': False,
#         'scf': False,
#         'control': False,
#     })
#     # =======================================================================
#     # DIRTY TRACKING (for auto-save)
#     # =======================================================================
    
#     _dirty_fields: Set[str] = field(default_factory=set)
#     _save_pending: bool = False
#     _last_calc_hash: Optional[str] = None
#     # =======================================================================
#     # INITIALIZATION
#     # =======================================================================
    
#     # def __post_init__(self):
#     #     """Initialize with defaults if needed."""
#     #     if self.config is None:
#     #         self.config = FatigueSessionConfig.create_default()
#     def __post_init__(self):
#         """Initialize with defaults if needed."""
#         if self.config is None:
#             self.config = FatigueSessionConfig.create_default()
        
#         # Ensure we always have a default joint for the UI
#         if self.joint is None:
#             self.joint = JointDefinition(
#                 joint_id='Default',
#                 weld_type=WeldType.PIPE_PIPE,
#                 crack_location=CrackLocation.EXTERNAL,
#                 zone=Zone.A,
#                 initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#             )
    
#     # =======================================================================
#     # HYDRATION (load from database)
#     # =======================================================================
    
#     def hydrate_from_session(self, session_data: FullSessionData):
#         """Hydrate state from full session data loaded from database."""
#         self.session_id = session_data.session_id
#         self.session_name = session_data.name
#         self.config = session_data.config
#         self.histogram_path = session_data.config.histogram_dataset_id
        
#         # Load first joint if available
#         if session_data.joints:
#             first_joint = session_data.joints[0]
#             self.joint_db_id = first_joint.db_id
#             self.joint = first_joint.definition
#             self._last_calc_hash = first_joint.inputs_hash  # ADD THIS
            
#             # Load result if exists
#             if first_joint.result:
#                 self.result = first_joint.result
#                 self.has_result = True
#                 self.status = AnalysisStatus.COMPLETE
        
#         # Clear dirty state after hydration
#         self._dirty_fields.clear()
#         self._save_pending = False
    
#     def hydrate_joint(self, joint_with_result: JointWithResult):
#         """
#         Hydrate state with a specific joint (e.g., from batch mode).
#         """
#         self.joint_db_id = joint_with_result.db_id
#         self.joint = joint_with_result.definition
        
#         # Load stored inputs hash
#         self._last_calc_hash = getattr(joint_with_result, 'inputs_hash', None)
        
#         if joint_with_result.result:
#             self.result = joint_with_result.result
#             self.has_result = True
#             self.status = AnalysisStatus.COMPLETE
#         else:
#             self.result = None
#             self.has_result = False
#             self.status = AnalysisStatus.READY if self.can_calculate else AnalysisStatus.IDLE
        
#         # Clear dirty state
#         self._dirty_fields.clear()
#         self._save_pending = False
    
#     # =======================================================================
#     # DIRTY TRACKING
#     # =======================================================================
    
#     def mark_dirty(self, field: str = 'config'):
#         """
#         Mark a field as dirty (needs saving).
        
#         Args:
#             field: Field name ('config', 'joint', 'histogram')
#         """
#         self._dirty_fields.add(field)
#         self._save_pending = True
    
#     def clear_dirty(self, field: Optional[str] = None):
#         """
#         Clear dirty state.
        
#         Args:
#             field: Specific field to clear, or None for all
#         """
#         if field:
#             self._dirty_fields.discard(field)
#         else:
#             self._dirty_fields.clear()
        
#         if not self._dirty_fields:
#             self._save_pending = False
    
#     @property
#     def is_dirty(self) -> bool:
#         """Check if any fields need saving."""
#         return len(self._dirty_fields) > 0
    
#     @property
#     def has_results(self) -> bool:
#         """Alias for has_result (for component compatibility)."""
#         return self.has_result
    
#     @property
#     def dirty_fields(self) -> Set[str]:
#         """Get set of dirty field names."""
#         return self._dirty_fields.copy()
    
#     # =======================================================================
#     # COMPUTED PROPERTIES
#     # =======================================================================
    
#     @property
#     def can_calculate(self) -> bool:
#         """Check if we have enough data to run calculation."""
#         if self.config is None:
#             return False
#         if self.is_calculating:
#             return False
#         if not self.histogram_path and not self.histogram:
#             return False
#         # Need either a joint or use default crack from somewhere
#         return True
    
#     @property
#     def status_text(self) -> str:
#         """Get human-readable status text."""
#         if self.is_calculating:
#             if self.progress_message:
#                 return self.progress_message
#             return f"Calculating... {self.progress:.0%}"
        
#         if self.status == AnalysisStatus.COMPLETE and self.has_result:
#             life = self.result.remaining_life_years
#             mode = self.result.failure_mode
            
#             # Check if inputs changed
#             if self.inputs_changed_since_calc:
#                 return f"! Inputs changed - Life was: {life:.1f} yrs"
            
#             return f"Life: {life:.1f} years ({mode})"
        
#         if self.status == AnalysisStatus.ERROR:
#             return f"Error: {self.last_error}"
        
#         if self.can_calculate:
#             return "Ready to calculate"
        
#         return "Configure inputs"

#     @property
#     def status_color(self) -> str:
#         """Get status color for UI."""
#         if self.is_calculating:
#             return 'blue'
#         if self.status == AnalysisStatus.COMPLETE:
#             if self.inputs_changed_since_calc:
#                 return 'orange'  # Warning color
#             return 'green'
#         if self.status == AnalysisStatus.ERROR:
#             return 'red'
#         if self.can_calculate:
#             return 'orange'
#         return 'grey'
    
#     # =======================================================================
#     # RESULT MANAGEMENT
#     # =======================================================================
    
#     def set_result(self, result: ResultWithHistory):
#         """Set analysis result."""
#         self.result = result
#         self.has_result = True
#         self.status = AnalysisStatus.COMPLETE
#         self.is_calculating = False
#         self.progress = 1.0
#         self.last_error = None
    
#     def clear_result(self):
#         """Clear current result (e.g., when inputs change significantly)."""
#         # Note: We don't clear has_result - old result stays until new calculation
#         self.status = AnalysisStatus.READY if self.can_calculate else AnalysisStatus.IDLE
    
#     def set_error(self, error: str):
#         """Set error state."""
#         self.status = AnalysisStatus.ERROR
#         self.last_error = error
#         self.is_calculating = False
#         self.progress = 0.0
    
#     # =======================================================================
#     # CALCULATION STATE
#     # =======================================================================
    
#     def start_calculation(self):
#         """Mark calculation as started."""
#         self.is_calculating = True
#         self.status = AnalysisStatus.CALCULATING
#         self.progress = 0.0
#         self.progress_message = "Starting..."
#         self.last_error = None
    
#     def update_progress(self, progress: float, message: str = ""):
#         """Update calculation progress."""
#         self.progress = progress
#         if message:
#             self.progress_message = message
    
#     def finish_calculation(self):
#         """Mark calculation as finished."""
#         self.is_calculating = False
#         self.progress = 1.0
#         self.progress_message = ""
    
#     # =======================================================================
#     # RESET
#     # =======================================================================
    
#     def reset(self):
#         """Reset to initial state (keep session info)."""
#         self.config = FatigueSessionConfig.create_default()
#         self.joint = None
#         self.joint_db_id = None
#         self.histogram = None
#         self.histogram_path = None
#         self.histogram_valid = False
#         self.result = None
#         self.has_result = False
#         self.status = AnalysisStatus.IDLE
#         self.is_calculating = False
#         self.progress = 0.0
#         self.last_error = None
#         self._dirty_fields.clear()
#         self._save_pending = False

#     # =======================================================================
#     # INPUT CHANGE DETECTION
#     # =======================================================================

#     @property
#     def current_inputs_hash(self) -> Optional[str]:
#         """Compute current inputs hash."""
#         if self.config is None or self.joint is None:
#             return None
        
#         from app.services.fatigue.types import compute_inputs_hash
#         return compute_inputs_hash(self.config, self.joint)

#     @property
#     def inputs_changed_since_calc(self) -> bool:
#         """Check if inputs have changed since last calculation."""
#         if not self.has_result:
#             return False  # No previous calc to compare to
        
#         if self._last_calc_hash is None:
#             return False  # No hash stored
        
#         current_hash = self.current_inputs_hash
#         if current_hash is None:
#             return False
        
#         return current_hash != self._last_calc_hash

#     @property 
#     def needs_recalculation(self) -> bool:
#         """Check if recalculation is needed."""
#         return self.has_result and self.inputs_changed_since_calc

#     def set_calc_hash(self, hash_value: str):
#         """Set the hash from last calculation."""
#         self._last_calc_hash = hash_value


#     # =======================================================================
#     # SAVE STATUS TRACKING
#     # =======================================================================
    
#     save_status: str = 'idle'  # 'idle', 'saving', 'saved', 'error'
#     save_error: Optional[str] = None
#     last_saved_at: Optional[str] = None
        



# # app/screens/fatigue/single/state.py
# """
# State management for single fatigue analysis screen.

# Works with new 3-table architecture:
# - FatigueSession: all inputs (mutable)
# - FatigueAnalysis: calculation snapshot (immutable)
# """

# from dataclasses import dataclass, field
# from typing import Optional, Dict, Any, Set
# from datetime import datetime

# from app.services.fatigue.fatigue_service import FatigueSession, FatigueAnalysis, SessionWithAnalysis
# from app.services.fatigue.types import FatigueHistogram


# @dataclass
# class FatigueSingleState:
#     """
#     UI state for single fatigue analysis screen.
    
#     Separates:
#     - session: Current editable inputs
#     - analysis: Latest calculation results (may be stale)
#     - UI state: Components, dirty tracking, etc.
#     """
    
#     # =======================================================================
#     # DATA STATE
#     # =======================================================================
    
#     # Core data
#     session: Optional[FatigueSession] = None
#     analysis: Optional[FatigueAnalysis] = None
    
#     # Histogram (loaded separately)
#     histogram: Optional[FatigueHistogram] = None
#     histogram_path: Optional[str] = None
#     histogram_valid: bool = False
#     histogram_error: Optional[str] = None
    
#     # =======================================================================
#     # UI STATE
#     # =======================================================================
    
#     # Component references
#     components: Dict[str, Any] = field(default_factory=dict)
    
#     # Panel expansion state
#     expanded_panels: Dict[str, bool] = field(default_factory=lambda: {
#         'geometry': True,
#         'material': True,
#         'crack': True,
#         'environment': False,
#         'scf': False,
#         'control': False,
#     })
    
#     # =======================================================================
#     # DIRTY TRACKING
#     # =======================================================================
    
#     _dirty_fields: Set[str] = field(default_factory=set)
    
#     # Save status
#     save_status: str = 'idle'  # 'idle', 'saving', 'saved', 'error'
#     save_error: Optional[str] = None
#     last_saved_at: Optional[str] = None
    
#     # =======================================================================
#     # CALCULATION STATE
#     # =======================================================================
    
#     is_calculating: bool = False
#     calc_progress: float = 0.0
#     calc_message: str = ''
    
#     # =======================================================================
#     # CONVENIENCE PROPERTIES
#     # =======================================================================
    
#     @property
#     def session_id(self) -> Optional[str]:
#         return self.session.id if self.session else None
    
#     @property
#     def session_name(self) -> str:
#         return self.session.name if self.session else 'Untitled'
    
#     @property
#     def has_result(self) -> bool:
#         return self.analysis is not None
    
#     @property
#     def result(self) -> Optional[FatigueAnalysis]:
#         return self.analysis
    
#     @property
#     def needs_recalc(self) -> bool:
#         """Check if inputs changed since last calculation."""
#         if self.analysis is None:
#             return True
#         if self.session is None:
#             return False
#         return self.session.inputs_hash != self.analysis.inputs_hash
    
#     @property
#     def can_calculate(self) -> bool:
#         """Check if calculation is possible."""
#         return (
#             self.session is not None
#             and self.histogram_valid
#             and not self.is_calculating
#         )
    
#     @property
#     def is_dirty(self) -> bool:
#         return len(self._dirty_fields) > 0
    
#     @property
#     def dirty_fields(self) -> Set[str]:
#         return self._dirty_fields.copy()
    
#     # =======================================================================
#     # METHODS
#     # =======================================================================
    
#     def hydrate(self, data: SessionWithAnalysis) -> None:
#         """Hydrate state from service data."""
#         self.session = data.session
#         self.analysis = data.analysis
#         self._dirty_fields.clear()
        
#         # Set histogram path from session
#         if self.session and self.session.histogram_dataset_id:
#             self.histogram_path = self.session.histogram_dataset_id
    
#     def mark_dirty(self, field: str = 'session') -> None:
#         """Mark that changes need saving."""
#         self._dirty_fields.add(field)
    
#     def clear_dirty(self) -> None:
#         """Clear dirty state after save."""
#         self._dirty_fields.clear()
    
#     def start_calculation(self) -> None:
#         """Mark calculation as started."""
#         self.is_calculating = True
#         self.calc_progress = 0.0
#         self.calc_message = 'Starting...'
    
#     def update_progress(self, progress: float, message: str) -> None:
#         """Update calculation progress."""
#         self.calc_progress = progress
#         self.calc_message = message
    
#     def finish_calculation(self) -> None:
#         """Mark calculation as finished."""
#         self.is_calculating = False
#         self.calc_progress = 1.0
#         self.calc_message = 'Complete'
    
#     def set_analysis(self, analysis: FatigueAnalysis) -> None:
#         """Set analysis result."""
#         self.analysis = analysis
#         # Update session's last_analysis_id
#         if self.session:
#             self.session.last_analysis_id = analysis.id
#             self.session.inputs_hash = analysis.inputs_hash
    
#     def set_error(self, error: str) -> None:
#         """Set calculation error."""
#         self.calc_message = f'Error: {error}'
    
#     # =======================================================================
#     # SESSION FIELD UPDATES
#     # =======================================================================
    
#     def update_field(self, field: str, value: Any) -> Dict[str, Any]:
#         """
#         Update a session field and return changes dict for service.
        
#         Returns dict of {field: value} for service.update_session()
#         """
#         if self.session is None:
#             return {}
        
#         # Update local state
#         if hasattr(self.session, field):
#             setattr(self.session, field, value)
        
#         self.mark_dirty()
#         return {field: value}
    
#     def update_fields(self, **kwargs) -> Dict[str, Any]:
#         """Update multiple fields at once."""
#         if self.session is None:
#             return {}
        
#         for field, value in kwargs.items():
#             if hasattr(self.session, field):
#                 setattr(self.session, field, value)
        
#         self.mark_dirty()
#         return kwargs
    
#     # =======================================================================
#     # HISTORY DATA (for charts)
#     # =======================================================================
    
#     def get_history(self) -> Dict[str, list]:
#         """Get history data for charts."""
#         if self.analysis is None:
#             return {}
#         return self.analysis.get_history()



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
    
    # @property
    # def status_text(self) -> str:
    #     """Status text for toolbar display."""
    #     return self.calc_message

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
    
    # @property
    # def status_color(self) -> str:
    #     """Status color for toolbar display."""
    #     if self.is_calculating:
    #         return 'primary'
    #     if self.save_status == 'saving':
    #         return 'warning'
    #     if self.save_status == 'error':
    #         return 'negative'
    #     if self.save_status == 'saved':
    #         return 'positive'
    #     if self.needs_recalc and self.has_result:
    #         return 'warning'
    #     if self.has_result:
    #         return 'positive'
    #     return 'grey'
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
    
    # @property
    # def needs_recalc(self) -> bool:
    #     """Check if inputs changed since last calculation."""
    #     if self.analysis is None:
    #         return True
    #     if self.session is None:
    #         return False
    #     return self.session.inputs_hash != self.analysis.inputs_hash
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