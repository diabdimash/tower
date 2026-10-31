import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from contextlib import contextmanager

@dataclass
class TimingResult:
    name: str
    duration: float
    children: List['TimingResult'] = field(default_factory=list)
    
    def add_child(self, child: 'TimingResult'):
        self.children.append(child)
    
    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'duration_ms': round(self.duration * 1000, 2),
            'children': [c.to_dict() for c in self.children]
        }

class PerformanceTimer:
    def __init__(self):
        self.timings: Dict[str, List[float]] = {}
        self.stack: List[TimingResult] = []
        self.root: Optional[TimingResult] = None
        
    @contextmanager
    def measure(self, name: str):
        """Context manager for timing code blocks."""
        start = time.perf_counter()
        result = TimingResult(name, 0)
        
        # Add to parent if exists
        if self.stack:
            self.stack[-1].add_child(result)
        else:
            self.root = result
            
        self.stack.append(result)
        
        try:
            yield
        finally:
            duration = time.perf_counter() - start
            result.duration = duration
            self.stack.pop()
            
            # Store in flat list too
            if name not in self.timings:
                self.timings[name] = []
            self.timings[name].append(duration)
    
    def get_summary(self) -> dict:
        """Get timing summary."""
        summary = {}
        for name, durations in self.timings.items():
            summary[name] = {
                'count': len(durations),
                'total_ms': round(sum(durations) * 1000, 2),
                'avg_ms': round(sum(durations) / len(durations) * 1000, 2),
                'min_ms': round(min(durations) * 1000, 2),
                'max_ms': round(max(durations) * 1000, 2)
            }
        return summary
    
    def get_tree(self) -> dict:
        """Get hierarchical timing tree."""
        return self.root.to_dict() if self.root else {}