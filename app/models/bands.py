from dataclasses import dataclass
from typing import Optional, List

@dataclass
class Band:
    lo: float
    hi: float
    bg: str  # hex without #
    fg: Optional[str] = None


DEFAULT_BANDS: List[Band] = [
    Band(0.00, 15.24, 'ef4444', 'FFFFFF'),   # Red - Critical
    Band(15.24, 20.84, 'f97316', 'FFFFFF'),  # Orange - Warning
    Band(20.84, 22.38, 'fbbf24', '000000'),  # Amber - Caution
    Band(22.38, 23.81, 'fde047', '000000'),  # Yellow - Marginal
    Band(23.81, 25.24, '84cc16', '000000'),  # Lime - Acceptable
    Band(25.24, 26.79, '22c55e', 'FFFFFF'),  # Green - Good
    Band(26.79, 32.39, '10b981', 'FFFFFF'),  # Emerald - Excellent
]
