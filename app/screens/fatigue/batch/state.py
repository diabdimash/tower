# # app/screens/fatigue/batch/state.py
# """State management for batch fatigue analysis screen."""

# from dataclasses import dataclass, field
# from typing import Optional, Dict, Any, List, Set
# from datetime import datetime
# from enum import Enum

# from app.services.fatigue.types import (
#     FatigueSessionConfig, JointDefinition, JointStatus,
#     FullSessionData, JointWithResult
# )


# class BatchPhase(Enum):
#     """Current phase of batch workflow."""
#     SETUP = 'setup'
#     READY = 'ready'
#     RUNNING = 'running'
#     COMPLETE = 'complete'
#     ERROR = 'error'


# @dataclass
# class JointRow:
#     """Joint data for table display."""
#     db_id: str
#     joint_id: str
#     weld_type: str
#     zone: str
#     crack_location: str
#     initial_a: float
#     initial_2c: float
#     embedment: float
#     status: str = 'pending'
#     remaining_life: Optional[float] = None
#     failure_mode: Optional[str] = None
#     error_message: Optional[str] = None
#     selected: bool = False
    
#     @classmethod
#     def from_joint_with_result(cls, jwr: JointWithResult) -> 'JointRow':
#         """Create from JointWithResult."""
#         return cls(
#             db_id=jwr.db_id,
#             joint_id=jwr.joint_id,
#             weld_type=jwr.definition.weld_type.value,
#             zone=jwr.definition.zone.value,
#             crack_location=jwr.definition.crack_location.value,
#             initial_a=jwr.definition.initial_crack.depth_mm,
#             initial_2c=jwr.definition.initial_crack.length_mm,
#             embedment=jwr.definition.initial_crack.embedment_mm,
#             status=jwr.status,
#             remaining_life=jwr.result.remaining_life_years if jwr.result else None,
#             failure_mode=jwr.result.failure_mode if jwr.result else None,
#             error_message=jwr.error_message,
#         )


# @dataclass
# class FatigueBatchState:
#     """
#     State container for batch fatigue analysis screen.
#     """
    
#     # =======================================================================
#     # SESSION IDENTIFICATION
#     # =======================================================================
    
#     session_id: Optional[str] = None
#     session_name: str = "New Batch Analysis"
    
#     # =======================================================================
#     # CONFIGURATION
#     # =======================================================================
    
#     config: Optional[FatigueSessionConfig] = None
    
#     # =======================================================================
#     # JOINTS DATA
#     # =======================================================================
    
#     joints: List[JointRow] = field(default_factory=list)
#     selected_joint_ids: List[str] = field(default_factory=list)
    
#     # =======================================================================
#     # BATCH EXECUTION STATE
#     # =======================================================================
    
#     phase: BatchPhase = BatchPhase.SETUP
#     is_running: bool = False
#     progress_current: int = 0
#     progress_total: int = 0
#     progress_message: str = ""
#     current_joint_id: Optional[str] = None
    
#     # =======================================================================
#     # STATISTICS
#     # =======================================================================
    
#     stats: Dict[str, Any] = field(default_factory=dict)
    
#     # =======================================================================
#     # UI STATE
#     # =======================================================================
    
#     last_error: Optional[str] = None
#     show_config_panel: bool = True
#     table_sort_column: str = 'joint_id'
#     table_sort_ascending: bool = True
#     table_filter_status: Optional[str] = None
    
#     # Component references
#     components: Dict[str, Any] = field(default_factory=dict)
    
#     # =======================================================================
#     # DIRTY TRACKING
#     # =======================================================================
    
#     _dirty_fields: Set[str] = field(default_factory=set)
#     _save_pending: bool = False
    
#     # =======================================================================
#     # INITIALIZATION
#     # =======================================================================
    
#     def __post_init__(self):
#         """Initialize with defaults if needed."""
#         if self.config is None:
#             self.config = FatigueSessionConfig.create_default()
    
#     # =======================================================================
#     # HYDRATION
#     # =======================================================================
    
#     def hydrate_from_session(self, session_data: FullSessionData):
#         """
#         Hydrate state from full session data.
        
#         Args:
#             session_data: Complete session data from service.load_full_session()
#         """
#         self.session_id = session_data.session_id
#         self.session_name = session_data.name
#         self.config = session_data.config
        
#         # Load joints
#         self.joints = [
#             JointRow.from_joint_with_result(jwr)
#             for jwr in session_data.joints
#         ]
        
#         # Determine phase
#         if self.complete_count == self.total_joints and self.total_joints > 0:
#             self.phase = BatchPhase.COMPLETE
#         elif self.total_joints > 0:
#             self.phase = BatchPhase.READY
#         else:
#             self.phase = BatchPhase.SETUP
        
#         # Clear dirty state
#         self._dirty_fields.clear()
#         self._save_pending = False
    
#     # =======================================================================
#     # DIRTY TRACKING
#     # =======================================================================
    
#     def mark_dirty(self, field: str = 'config'):
#         """Mark a field as dirty."""
#         self._dirty_fields.add(field)
#         self._save_pending = True
    
#     def clear_dirty(self, field: Optional[str] = None):
#         """Clear dirty state."""
#         if field:
#             self._dirty_fields.discard(field)
#         else:
#             self._dirty_fields.clear()
        
#         if not self._dirty_fields:
#             self._save_pending = False
    
#     @property
#     def is_dirty(self) -> bool:
#         return len(self._dirty_fields) > 0
    
#     # =======================================================================
#     # RESET
#     # =======================================================================
    
#     def reset(self):
#         """Reset to initial state."""
#         self.config = FatigueSessionConfig.create_default()
#         self.joints = []
#         self.selected_joint_ids = []
#         self.phase = BatchPhase.SETUP
#         self.is_running = False
#         self.progress_current = 0
#         self.progress_total = 0
#         self.stats = {}
#         self.last_error = None
#         self._dirty_fields.clear()
#         self._save_pending = False
    
#     # =======================================================================
#     # COMPUTED PROPERTIES
#     # =======================================================================
    
#     @property
#     def total_joints(self) -> int:
#         return len(self.joints)
    
#     @property
#     def pending_count(self) -> int:
#         return sum(1 for j in self.joints if j.status == 'pending')
    
#     @property
#     def complete_count(self) -> int:
#         return sum(1 for j in self.joints if j.status == 'complete')
    
#     @property
#     def error_count(self) -> int:
#         return sum(1 for j in self.joints if j.status == 'error')
    
#     @property
#     def can_run(self) -> bool:
#         """Check if we can start batch analysis."""
#         if self.is_running:
#             return False
#         if self.total_joints == 0:
#             return False
#         if self.pending_count == 0:
#             return False
#         # Check histogram path
#         if not self.config or not self.config.histogram_dataset_id:
#             return False
#         return True
    
#     @property
#     def can_import(self) -> bool:
#         """Check if we can import joints."""
#         return not self.is_running
    
#     @property
#     def has_selection(self) -> bool:
#         return len(self.selected_joint_ids) > 0
    
#     @property
#     def status_text(self) -> str:
#         """Get current status text."""
#         if self.is_running:
#             return f"Processing {self.progress_current}/{self.progress_total}..."
        
#         if self.phase == BatchPhase.COMPLETE:
#             return f"Complete: {self.complete_count}/{self.total_joints} successful"
        
#         if self.phase == BatchPhase.ERROR:
#             return f"Error: {self.last_error}"
        
#         if self.total_joints == 0:
#             return "Import joints to begin"
        
#         if not self.config or not self.config.histogram_dataset_id:
#             return "Set histogram path"
        
#         return f"{self.pending_count} pending, {self.complete_count} complete"
    
#     @property
#     def progress_percent(self) -> float:
#         if self.progress_total == 0:
#             return 0
#         return self.progress_current / self.progress_total
    
#     # =======================================================================
#     # JOINT STATUS MANAGEMENT
#     # =======================================================================
    
#     def update_joint_status(self, db_id: str, status: str, 
#                            remaining_life: float = None,
#                            failure_mode: str = None,
#                            error_message: str = None):
#         """Update status for a specific joint."""
#         for joint in self.joints:
#             if joint.db_id == db_id:
#                 joint.status = status
#                 if remaining_life is not None:
#                     joint.remaining_life = remaining_life
#                 if failure_mode is not None:
#                     joint.failure_mode = failure_mode
#                 if error_message is not None:
#                     joint.error_message = error_message
#                 break
    
#     # =======================================================================
#     # SELECTION MANAGEMENT
#     # =======================================================================
    
#     def select_all(self):
#         """Select all joints."""
#         self.selected_joint_ids = [j.db_id for j in self.joints]
#         for j in self.joints:
#             j.selected = True
    
#     def deselect_all(self):
#         """Deselect all joints."""
#         self.selected_joint_ids = []
#         for j in self.joints:
#             j.selected = False
    
#     def toggle_selection(self, db_id: str):
#         """Toggle selection for a joint."""
#         if db_id in self.selected_joint_ids:
#             self.selected_joint_ids.remove(db_id)
#         else:
#             self.selected_joint_ids.append(db_id)
        
#         for j in self.joints:
#             if j.db_id == db_id:
#                 j.selected = not j.selected
#                 break
    
#     # =======================================================================
#     # FILTERING & SORTING
#     # =======================================================================
    
#     def get_filtered_joints(self) -> List[JointRow]:
#         """Get joints filtered by current filter settings."""
#         joints = self.joints
        
#         # Filter by status
#         if self.table_filter_status:
#             joints = [j for j in joints if j.status == self.table_filter_status]
        
#         # Sort
#         reverse = not self.table_sort_ascending
#         if self.table_sort_column == 'joint_id':
#             joints = sorted(joints, key=lambda x: x.joint_id, reverse=reverse)
#         elif self.table_sort_column == 'remaining_life':
#             joints = sorted(joints, key=lambda x: x.remaining_life or 999, reverse=reverse)
#         elif self.table_sort_column == 'status':
#             joints = sorted(joints, key=lambda x: x.status, reverse=reverse)
        
#         return joints





# app/screens/fatigue/batch/state.py
"""
State management for batch fatigue analysis screen.

KEY PRINCIPLE: Each "joint" in batch mode IS a FatigueSession with batch_id set.
Uses SessionWithAnalysis directly from FatigueService - no intermediate models.
Database is the single source of truth.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Set
from enum import Enum

# Import from service - these are the ONLY data models we use
from app.services.fatigue.fatigue_service import (
    FatigueSession,
    FatigueAnalysis,
    SessionWithAnalysis,
)


class BatchPhase(Enum):
    """Current phase of batch workflow."""
    EMPTY = 'empty'        # No sessions imported
    READY = 'ready'        # Has sessions, ready to run
    RUNNING = 'running'    # Batch execution in progress
    COMPLETE = 'complete'  # All sessions calculated
    PARTIAL = 'partial'    # Some sessions have results, some pending/error


# ===========================================================================
# SIMPLE PRESET FIELDS (for quick configuration)
# ===========================================================================

SIMPLE_PRESET_FIELDS = [
    'outer_diameter_mm',
    'wall_thickness_mm', 
    'environment',
    'cathodic_protection',
    'water_depth_ft',
    'max_years',
]

# ===========================================================================
# DETAILED PRESET FIELDS (all configurable fields)
# ===========================================================================

DETAILED_PRESET_FIELDS = [
    # Geometry
    'outer_diameter_mm',
    'wall_thickness_mm',
    # Material - Pipe-Pipe
    'pp_yield_mpa',
    'pp_ultimate_mpa',
    'pp_elastic_modulus_mpa',
    'pp_poisson_ratio',
    'pp_ctod_mm',
    # Material - Pipe-Flange
    'pf_yield_mpa',
    'pf_ultimate_mpa',
    'pf_elastic_modulus_mpa',
    'pf_poisson_ratio',
    'pf_ctod_mm',
    # SCF - Pipe-Pipe
    'scf_pp_ktm',
    'scf_pp_ktb',
    'scf_pp_ksr',
    # SCF - Pipe-Flange
    'scf_pf_ktm',
    'scf_pf_ktb',
    'scf_pf_ksr',
    # Weld geometry
    'weld_attachment_length_mm',
    'weld_hi_low_mm',
    'weld_wt_tolerance_percent',
    # Environment
    'environment',
    'cathodic_protection',
    'in_weld',
    'water_depth_ft',
    # Control
    'n_blocks',
    'n_increments',
    'max_years',
    'bs7910_version',
]

# Fields that come from Excel import (per-session, not shared)
PER_SESSION_FIELDS = [
    'name',  # Joint ID becomes session name
    'weld_type',
    'initial_a_mm',
    'initial_2c_mm',
    'embedment_p_mm',
    'crack_location',
    'zone',
]


@dataclass
class FatigueBatchState:
    """
    State container for batch fatigue analysis screen.
    
    Architecture:
    - sessions: List[SessionWithAnalysis] directly from FatigueService
    - shared_defaults: Dict of fields to apply to new/imported sessions
    - Selection/focus: UI-only state for table interaction
    - Run state: Progress tracking during batch execution
    """
    
    # =======================================================================
    # BATCH IDENTIFICATION
    # =======================================================================
    
    batch_id: Optional[str] = None
    batch_name: str = "New Batch"
    batch_description: Optional[str] = None
    
    # =======================================================================
    # SESSIONS DATA (directly from FatigueService)
    # =======================================================================
    
    # List of SessionWithAnalysis - SAME model used in single mode
    # Each "joint" IS a FatigueSession with batch_id set
    sessions: List[SessionWithAnalysis] = field(default_factory=list)
    
    # =======================================================================
    # SHARED DEFAULTS (for import & bulk operations)
    # =======================================================================
    
    # Applied when importing new sessions or bulk editing
    # Keys MUST match FatigueSession field names exactly
    shared_defaults: Dict[str, Any] = field(default_factory=lambda: {
        # Geometry
        # 'outer_diameter_mm': 323.85,
        # 'wall_thickness_mm': 31.75,
        # # Environment
        # 'environment': 'MARINE',
        # 'cathodic_protection': '-850',
        # 'in_weld': 1,
        'water_depth_ft': 5000,
        # Control
        # 'max_years': 60,
        # 'n_blocks': 1,
        # 'n_increments': 100,
        # 'bs7910_version': 2015,
    })
    
    # Histogram path (shared across all sessions in batch)
    histogram_path: Optional[str] = None
    
    # =======================================================================
    # SELECTION STATE (UI only - not persisted)
    # =======================================================================
    
    selected_session_ids: Set[str] = field(default_factory=set)
    focused_session_id: Optional[str] = None  # For quick-edit panel
    
    # =======================================================================
    # EXECUTION STATE
    # =======================================================================
    
    is_running: bool = False
    run_progress: float = 0.0  # 0.0 - 1.0
    run_current: int = 0
    run_total: int = 0
    run_current_name: str = ''
    run_errors: List[Dict[str, str]] = field(default_factory=list)  # [{session_id, name, error}]
    cancel_requested: bool = False
    
    # =======================================================================
    # UI STATE
    # =======================================================================
    
    phase: BatchPhase = BatchPhase.EMPTY
    
    # Table state
    sort_column: str = 'name'
    sort_ascending: bool = True
    filter_status: Optional[str] = None  # None, 'pending', 'complete', 'stale'
    search_query: str = ''
    
    # Panel visibility
    show_settings_panel: bool = True
    show_quick_edit: bool = True
    settings_expanded: bool = True
    
    # Component references (for refresh calls)
    components: Dict[str, Any] = field(default_factory=dict)
    
    # =======================================================================
    # SAVE STATUS (per-session tracking for inline edits)
    # =======================================================================
    
    # session_id -> 'idle' | 'saving' | 'saved' | 'error'
    session_save_status: Dict[str, str] = field(default_factory=dict)
    
    # =======================================================================
    # COMPUTED PROPERTIES - Counts
    # =======================================================================
    
    @property
    def total_count(self) -> int:
        """Total number of sessions in batch."""
        return len(self.sessions)
    
    @property
    def pending_count(self) -> int:
        """Sessions that need calculation (no analysis)."""
        return sum(1 for s in self.sessions if s.analysis is None)
    
    @property
    def complete_count(self) -> int:
        """Sessions with up-to-date results."""
        return sum(1 for s in self.sessions if s.analysis and not s.needs_recalc)
    
    @property
    def stale_count(self) -> int:
        """Sessions with outdated results (inputs changed)."""
        return sum(1 for s in self.sessions if s.analysis and s.needs_recalc)
    
    @property
    def needs_calc_count(self) -> int:
        """Sessions that need (re)calculation."""
        return sum(1 for s in self.sessions if s.analysis is None or s.needs_recalc)
    
    # =======================================================================
    # COMPUTED PROPERTIES - Status
    # =======================================================================
    
    @property
    def can_run(self) -> bool:
        """Check if batch can be executed."""
        return (
            not self.is_running
            and self.total_count > 0
            and self.needs_calc_count > 0
            and self.histogram_path is not None
        )
    
    @property
    def has_selection(self) -> bool:
        """Check if any sessions are selected."""
        return len(self.selected_session_ids) > 0
    
    @property
    def selection_count(self) -> int:
        """Number of selected sessions."""
        return len(self.selected_session_ids)
    
    @property
    def all_selected(self) -> bool:
        """Check if all (filtered) sessions are selected."""
        filtered = self.get_filtered_sessions()
        if not filtered:
            return False
        return all(s.session.id in self.selected_session_ids for s in filtered)
    
    @property
    def status_text(self) -> str:
        """Human-readable status for toolbar."""
        if self.is_running:
            return f"Running {self.run_current}/{self.run_total}: {self.run_current_name}"
        
        if self.total_count == 0:
            return "Import sessions to begin"
        
        if not self.histogram_path:
            return "! Set histogram path to run"
        
        if self.needs_calc_count == 0:
            return f"OK All {self.complete_count} sessions complete"
        
        parts = []
        if self.complete_count > 0:
            parts.append(f"{self.complete_count} complete")
        if self.pending_count > 0:
            parts.append(f"{self.pending_count} pending")
        if self.stale_count > 0:
            parts.append(f"{self.stale_count} need recalc")
        
        return " · ".join(parts)
    
    @property
    def status_color(self) -> str:
        """Status color for UI."""
        if self.is_running:
            return 'primary'
        if self.total_count == 0:
            return 'grey'
        if not self.histogram_path:
            return 'warning'
        if self.needs_calc_count == 0:
            return 'positive'
        return 'grey'
    
    # =======================================================================
    # COMPUTED PROPERTIES - Statistics
    # =======================================================================
    
    @property
    def life_statistics(self) -> Dict[str, Any]:
        """Calculate life statistics from completed sessions."""
        lives = [
            s.analysis.remaining_life_years
            for s in self.sessions
            if s.analysis and not s.needs_recalc
        ]
        
        if not lives:
            return {}
        
        return {
            'min': min(lives),
            'max': max(lives),
            'mean': sum(lives) / len(lives),
            'count': len(lives),
            'below_10': sum(1 for l in lives if l < 10),
            'below_25': sum(1 for l in lives if l < 25),
        }
    
    @property
    def failure_mode_counts(self) -> Dict[str, int]:
        """Count failure modes from completed sessions."""
        counts: Dict[str, int] = {}
        for s in self.sessions:
            if s.analysis and not s.needs_recalc:
                mode = s.analysis.failure_mode
                counts[mode] = counts.get(mode, 0) + 1
        return counts
    
    # =======================================================================
    # SESSION ACCESS
    # =======================================================================
    
    def get_session(self, session_id: str) -> Optional[SessionWithAnalysis]:
        """Get session by ID."""
        for s in self.sessions:
            if s.session.id == session_id:
                return s
        return None
    
    def get_focused_session(self) -> Optional[SessionWithAnalysis]:
        """Get currently focused session for quick-edit panel."""
        if self.focused_session_id:
            return self.get_session(self.focused_session_id)
        return None
    
    def get_selected_sessions(self) -> List[SessionWithAnalysis]:
        """Get all selected sessions."""
        return [s for s in self.sessions if s.session.id in self.selected_session_ids]
    
    def get_filtered_sessions(self) -> List[SessionWithAnalysis]:
        """Get sessions filtered and sorted by current settings."""
        result = list(self.sessions)
        
        # Apply search filter
        if self.search_query:
            query = self.search_query.lower()
            result = [s for s in result if query in s.session.name.lower()]
        
        # Apply status filter
        if self.filter_status == 'pending':
            result = [s for s in result if s.analysis is None]
        elif self.filter_status == 'complete':
            result = [s for s in result if s.analysis and not s.needs_recalc]
        elif self.filter_status == 'stale':
            result = [s for s in result if s.analysis and s.needs_recalc]
        
        # Apply sorting
        reverse = not self.sort_ascending
        if self.sort_column == 'name':
            result = sorted(result, key=lambda s: s.session.name.lower(), reverse=reverse)
        elif self.sort_column == 'life':
            def life_key(s):
                if s.analysis:
                    return s.analysis.remaining_life_years
                return float('inf') if self.sort_ascending else float('-inf')
            result = sorted(result, key=life_key, reverse=reverse)
        elif self.sort_column == 'status':
            def status_key(s):
                if s.analysis is None:
                    return 0  # pending
                elif s.needs_recalc:
                    return 1  # stale
                else:
                    return 2  # complete
            result = sorted(result, key=status_key, reverse=reverse)
        elif self.sort_column == 'weld_type':
            result = sorted(result, key=lambda s: s.session.weld_type, reverse=reverse)
        elif self.sort_column == 'zone':
            result = sorted(result, key=lambda s: s.session.zone, reverse=reverse)
        
        return result
    
    def get_session_status(self, session_id: str) -> str:
        """Get display status for a session."""
        item = self.get_session(session_id)
        if not item:
            return 'unknown'
        if item.analysis is None:
            return 'pending'
        if item.needs_recalc:
            return 'stale'
        return 'complete'
    
    # =======================================================================
    # SELECTION MANAGEMENT
    # =======================================================================
    
    def select_session(self, session_id: str):
        """Add session to selection."""
        self.selected_session_ids.add(session_id)
    
    def deselect_session(self, session_id: str):
        """Remove session from selection."""
        self.selected_session_ids.discard(session_id)
    
    def toggle_selection(self, session_id: str):
        """Toggle session selection."""
        if session_id in self.selected_session_ids:
            self.selected_session_ids.discard(session_id)
        else:
            self.selected_session_ids.add(session_id)
    
    def select_all_filtered(self):
        """Select all currently filtered sessions."""
        for s in self.get_filtered_sessions():
            self.selected_session_ids.add(s.session.id)
    
    def deselect_all(self):
        """Clear selection."""
        self.selected_session_ids.clear()
    
    def focus_session(self, session_id: Optional[str]):
        """Set focused session for quick-edit panel."""
        self.focused_session_id = session_id
    
    # =======================================================================
    # STATE UPDATES
    # =======================================================================
    
    def update_phase(self):
        """Update phase based on current state."""
        if self.is_running:
            self.phase = BatchPhase.RUNNING
        elif self.total_count == 0:
            self.phase = BatchPhase.EMPTY
        elif self.needs_calc_count == 0:
            self.phase = BatchPhase.COMPLETE
        elif self.complete_count > 0:
            self.phase = BatchPhase.PARTIAL
        else:
            self.phase = BatchPhase.READY
    
    def start_run(self, total: int):
        """Mark batch run as started."""
        self.is_running = True
        self.run_total = total
        self.run_current = 0
        self.run_progress = 0.0
        self.run_current_name = ''
        self.run_errors.clear()
        self.cancel_requested = False
        self.update_phase()
    
    def update_run_progress(self, current: int, name: str):
        """Update run progress."""
        self.run_current = current
        self.run_current_name = name
        self.run_progress = current / self.run_total if self.run_total > 0 else 0
    
    def add_run_error(self, session_id: str, name: str, error: str):
        """Record a run error."""
        self.run_errors.append({
            'session_id': session_id,
            'name': name,
            'error': error,
        })
    
    def finish_run(self):
        """Mark batch run as finished."""
        self.is_running = False
        self.run_progress = 1.0
        self.cancel_requested = False
        self.update_phase()
    
    # =======================================================================
    # HYDRATION (from service data)
    # =======================================================================
    
    def hydrate(
        self,
        batch_id: str,
        batch_info: Dict[str, Any],
        sessions: List[SessionWithAnalysis]
    ):
        """
        Hydrate state from service data.
        
        Args:
            batch_id: Batch ID
            batch_info: Batch metadata from get_batch()
            sessions: List of SessionWithAnalysis from get_batch_sessions()
        """
        import json
        
        self.batch_id = batch_id
        self.batch_name = batch_info.get('name', 'Batch')
        self.batch_description = batch_info.get('description')
        
        # Load shared defaults from batch config
        default_config = batch_info.get('default_config_json')
        if default_config:
            try:
                saved_defaults = json.loads(default_config)
                self.shared_defaults.update(saved_defaults)
            except:
                pass
        
        # Sessions directly from service
        self.sessions = sessions
        
        # Extract histogram path from first session or batch defaults
        if not self.histogram_path:
            # Try batch defaults first
            hist_path = self.shared_defaults.get('histogram_dataset_id')
            if hist_path:
                self.histogram_path = hist_path
            # Then try first session
            elif sessions:
                first = sessions[0].session
                if first.histogram_dataset_id:
                    self.histogram_path = first.histogram_dataset_id
        
        # Reset UI state
        self.selected_session_ids.clear()
        self.focused_session_id = None
        self.session_save_status.clear()
        
        # Update phase
        self.update_phase()
    
    def refresh_sessions(self, sessions: List[SessionWithAnalysis]):
        """
        Refresh sessions list after DB changes.
        
        Preserves selection where possible.
        """
        self.sessions = sessions
        
        # Clean up selection (remove IDs that no longer exist)
        valid_ids = {s.session.id for s in sessions}
        self.selected_session_ids &= valid_ids
        
        if self.focused_session_id and self.focused_session_id not in valid_ids:
            self.focused_session_id = None
        
        # Clean up save status
        self.session_save_status = {
            k: v for k, v in self.session_save_status.items()
            if k in valid_ids
        }
        
        self.update_phase()
    
    # =======================================================================
    # SHARED DEFAULTS MANAGEMENT
    # =======================================================================
    
    def get_simple_defaults(self) -> Dict[str, Any]:
        """Get only simple preset fields."""
        return {k: self.shared_defaults.get(k) for k in SIMPLE_PRESET_FIELDS if k in self.shared_defaults}
    
    def get_detailed_defaults(self) -> Dict[str, Any]:
        """Get all detailed preset fields."""
        return {k: self.shared_defaults.get(k) for k in DETAILED_PRESET_FIELDS if k in self.shared_defaults}
    
    def apply_preset(self, config: Dict[str, Any]):
        """Apply preset configuration to shared defaults."""
        self.shared_defaults.update(config)
        
        # Special handling for histogram
        if 'histogram_dataset_id' in config:
            self.histogram_path = config['histogram_dataset_id']