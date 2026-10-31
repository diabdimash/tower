# app/services/core/analysis_registry.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Type

class AnalysisEngine(ABC):
    """Base class for all analysis engines."""
    
    @property
    @abstractmethod
    def analysis_type(self) -> str:
        """Unique identifier for this analysis type."""
        pass
    
    @abstractmethod
    def run(self, dataset_id: str, inputs: Dict[str, Any], 
            grid_data: Any) -> Dict[str, Any]:
        """Run the analysis and return results."""
        pass
    
    @abstractmethod
    def get_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Extract summary metrics from results."""
        pass

class AnalysisRegistry:
    """Registry for all analysis types."""
    
    def __init__(self):
        self._engines: Dict[str, AnalysisEngine] = {}
    
    def register(self, engine: AnalysisEngine):
        """Register an analysis engine."""
        self._engines[engine.analysis_type] = engine
    
    def get(self, analysis_type: str) -> AnalysisEngine:
        """Get an analysis engine by type."""
        if analysis_type not in self._engines:
            raise ValueError(f"Unknown analysis type: {analysis_type}")
        return self._engines[analysis_type]
    
    def list_types(self) -> list:
        """List all registered analysis types."""
        return list(self._engines.keys())