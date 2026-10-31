# # app/app_context.py
# from dataclasses import dataclass
# from pathlib import Path
# from app.services.database import DatabaseCore
# from app.services.core.analysis_registry import AnalysisRegistry
# from app.services.core.analysis_service import AnalysisService
# from app.services.core.session_service import SessionService
# from app.services.core.input_service import InputService  # Add this
# from app.services.dataset_store import DatasetStore
# from app.services.parallel_calc_executor import ParallelCalcExecutor  # Add this
# from app.services.calc_engine import CalcEngine  # Keep for legacy
# from app.analyses.corrosion_lml import CorrosionLMLEngine

# @dataclass
# class AppContext:
#     # Core services
#     db: DatabaseCore
#     registry: AnalysisRegistry
#     analysis_service: AnalysisService  # Changed from 'analysis' to match our code
#     session_service: SessionService    # Changed from 'sessions' to match our code
#     input_service: InputService        # Added
#     datasets: DatasetStore
#     parallel_executor: ParallelCalcExecutor  # Added
    
#     # Legacy (keep temporarily for backward compatibility)
#     calc: CalcEngine

# def build_context(data_root: Path):
#     # Initialize database
#     db = DatabaseCore(data_root / 'metadata.db')
    
#     # Initialize registry and register engines
#     registry = AnalysisRegistry()
#     registry.register(CorrosionLMLEngine())
#     # Future: registry.register(FatigueEngine())
#     # Future: registry.register(StressEngine())
    
#     # Initialize services
#     analysis_service = AnalysisService(db, registry, data_root)
#     session_service = SessionService(db)
#     input_service = InputService(db)
#     datasets = DatasetStore(root=data_root, db=db)
#     parallel_executor = ParallelCalcExecutor()
    
#     # Legacy
#     calc = CalcEngine()
    
#     return AppContext(
#         db=db,
#         registry=registry,
#         analysis_service=analysis_service,
#         session_service=session_service,
#         input_service=input_service,
#         datasets=datasets,
#         parallel_executor=parallel_executor,
#         calc=calc
#     )



# app/app_context.py
from dataclasses import dataclass
from pathlib import Path
from app.services.database import DatabaseCore
from app.services.core.analysis_registry import AnalysisRegistry
from app.services.core.analysis_service import AnalysisService
from app.services.core.session_service import SessionService
from app.services.core.input_service import InputService
from app.services.dataset_store import DatasetStore
from app.services.parallel_calc_executor import ParallelCalcExecutor
from app.services.calc_engine import CalcEngine
from app.analyses.corrosion_lml import CorrosionLMLEngine
from app.services.batch_service import BatchService
from app.services.cleanliness_cache import CleanlinessCache
from app.services.preset_service import PresetService
from typing import TYPE_CHECKING, Optional
if TYPE_CHECKING:
    from app.services.fatigue import FatigueService

@dataclass
class AppContext:
    """Central dependency injection container for the application."""
    
    # Core services
    db: DatabaseCore
    datasets: DatasetStore
    session_service: SessionService
    analysis_service: AnalysisService
    input_service: InputService
    batch_service: BatchService 
    preset_service: PresetService
    # Analysis engines
    registry: AnalysisRegistry
    calc: CalcEngine  # Core calculation engine
    
    # Caching
    cleanliness_cache: CleanlinessCache 

    # Utilities
    parallel_executor: ParallelCalcExecutor
    
    # Paths
    data_root: Path

    _fatigue_service: Optional['FatigueService'] = None

    @property
    def fatigue_service(self) -> 'FatigueService':
        """Main API for fatigue module."""
        if self._fatigue_service is None:
            from app.services.fatigue import FatigueService
            histogram_path = self.data_root / 'histograms'
            self._fatigue_service = FatigueService(
                db=self.db,
                histogram_base_path=histogram_path
            )
        return self._fatigue_service

def build_context(data_root: Path) -> AppContext:
    """Build application context with all dependencies properly wired."""
    
    # Ensure data directories exist
    data_root = Path(data_root)
    data_root.mkdir(parents=True, exist_ok=True)
    
    db_path = data_root / 'metadata.db'
    # Initialize database (creates schema if needed)
    db = DatabaseCore(db_path)
    
    # Initialize data storage
    datasets = DatasetStore(root=data_root, db=db)
    
    # Initialize core services
    session_service = SessionService(db)
    input_service = InputService(db)
    
    # Initialize analysis registry and register engines
    registry = AnalysisRegistry()
    registry.register(CorrosionLMLEngine())
    # Register fatigue engine
    # histogram_path = data_root / 'histograms'  # Or configure as needed
    # fatigue_engine = FatigueEngine(histogram_base_path=histogram_path)
    # registry.register(fatigue_engine)

    # Future engines can be registered here:
    # registry.register(FatigueEngine())
    # registry.register(StressEngine())
    
    # Initialize analysis service with all dependencies
    analysis_service = AnalysisService(
        db=db,
        registry=registry,
        session_service=session_service,  
        datasets=datasets
    )
    
    preset_service = PresetService(db)

    batch_service = BatchService(
        db=db,
        analysis_service=analysis_service,
        session_service=session_service,
        datasets=datasets,
        preset_service=preset_service
    )

    # Initialize calculation engine (contains core algorithms)
    calc = CalcEngine()
    
    # Initialize parallel executor for batch processing
    parallel_executor = ParallelCalcExecutor(
        batch_service=batch_service,
        db_path=str(db_path), 
        max_workers=8
    )
    
    cleanliness_cache = CleanlinessCache(datasets)

    

    return AppContext(
        db=db,
        datasets=datasets,
        session_service=session_service,
        analysis_service=analysis_service,
        input_service=input_service,
        batch_service=batch_service,
        preset_service=preset_service, 
        registry=registry,
        calc=calc,
        cleanliness_cache=cleanliness_cache,
        parallel_executor=parallel_executor,
        data_root=data_root
    )

# Optional: Add helper methods to AppContext
def extend_app_context():
    """Add helper methods to AppContext class."""
    
    def get_or_create_session(self, session_id: str = None, 
                            session_type: str = 'single',
                            name: str = None) -> str:
        """Get existing session or create new one."""
        if session_id:
            session = self.session_service.get_session(session_id)
            if session:
                return session_id
        
        # Create new session
        from datetime import datetime
        if not name:
            name = f"Analysis {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        return self.session_service.create_session(
            session_type=session_type,
            name=name
        )
    
    def run_analysis_for_session(self, session_id: str) -> str:
        """Run analysis for a session's current state."""
        session = self.session_service.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        if not session.get('dataset_id'):
            raise ValueError("Session has no dataset")
        
        # Get current grid
        grid_data = self.datasets.get_grid(session['dataset_id'])
        
        # Run analysis
        return self.analysis_service.run_analysis(
            analysis_type='corrosion_lml',
            session_id=session_id,
            dataset_id=session['dataset_id'],
            inputs=session.get('current_inputs', {}),
            grid_data=grid_data
        )
    
    def get_session_status(self, session_id: str) -> dict:
        """Get comprehensive session status."""
        session = self.session_service.get_session(session_id)
        if not session:
            return {'exists': False}
        
        status = {
            'exists': True,
            'type': session['type'],
            'has_dataset': bool(session.get('dataset_id')),
            'has_inputs': bool(session.get('current_inputs')),
            'has_results': bool(session.get('current_results')),
            'needs_recalc': session.get('needs_recalc', False),
            'last_calculated': session.get('last_calculated_at'),
            'from_batch': bool(session.get('source_batch_item_id')) 
        }
        
        
        return status
    
    def open_batch_item(self, batch_id: str, item_id: str) -> str:
        """Open a batch item in a regular session for viewing."""
        return self.batch_service.open_batch_item_in_session(batch_id, item_id)
    
    def get_batch_status(self, batch_id: str) -> dict:
        """Get batch session status."""
        batch = self.batch_service.get_batch_session(batch_id)
        if not batch:
            return {'exists': False}
        
        items = batch.get('items', [])
        return {
            'exists': True,
            'name': batch['name'],
            'total_items': len(items),
            'completed': sum(1 for i in items if i['status'] == 'complete'),
            'pending': sum(1 for i in items if i['status'] == 'pending'),
            'errors': sum(1 for i in items if i['status'] == 'error'),
            'created_at': batch.get('created_at')
        }
    
    # Add methods to AppContext class
    AppContext.get_or_create_session = get_or_create_session
    AppContext.run_analysis_for_session = run_analysis_for_session
    AppContext.get_session_status = get_session_status
    AppContext.open_batch_item = open_batch_item  # New
    AppContext.get_batch_status = get_batch_status

# Apply extensions
extend_app_context()