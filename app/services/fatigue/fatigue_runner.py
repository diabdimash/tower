# app/services/fatigue/fatigue_runner.py
"""
Fatigue calculation orchestration.

Builds inputs from session and its stress histogram, runs calculator.
Does NOT touch database or histogram files - that's the service's job.
"""

import logging
from typing import Optional, Callable
from datetime import datetime

from engine.fatigue.types import (
    CrackGrowthResult, FatigueHistogram,
    WeldType, CrackLocation, ParisLawParams,
)
from engine.fatigue.assessment import INPUT_NAMES, build_input
from engine.fatigue.crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput

# Import FatigueSession type for type hints only
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .fatigue_service import FatigueSession

logger = logging.getLogger(__name__)


class FatigueRunner:
    """
    Orchestrates fatigue calculations.

    Stateless - receives session data and its histogram, returns results.
    Does NOT access database.
    """

    def run(
        self,
        session: 'FatigueSession',
        histogram: FatigueHistogram,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> CrackGrowthResult:
        """
        Run fatigue analysis for a session.

        Args:
            session: Complete session with all inputs
            histogram: The session's stress histogram
            progress_callback: Optional progress updates

        Returns:
            CrackGrowthResult with calculation results
        """
        start_time = datetime.now()

        if progress_callback:
            progress_callback(0.1, "Building inputs...")

        # Build calculator input
        calc_input = self._build_input(session, histogram)

        if progress_callback:
            progress_callback(0.15, "Running crack growth analysis...")

        # Run calculation
        calculator = CrackGrowthCalculator(calc_input)
        result = calculator.run(progress_callback)

        # Add timing
        result.calculation_time_seconds = (datetime.now() - start_time).total_seconds()

        logger.info(
            f"Analysis complete: {result.remaining_life_years:.1f} years, "
            f"mode={result.failure_mode.value}, time={result.calculation_time_seconds:.2f}s"
        )

        return result

    def _build_input(self, session: 'FatigueSession', histogram: FatigueHistogram) -> CrackGrowthInput:
        """Build calculator input from session, the same way v2 does (engine.fatigue.assessment)."""
        # The session's primary_membrane_mpa holds the design yield the engine calls design_yield_mpa
        inputs = {name: getattr(session, 'primary_membrane_mpa' if name == 'design_yield_mpa' else name)
                  for name in INPUT_NAMES}
        return build_input(inputs, histogram, session.name or session.id)

    def _get_paris_law(self, session: 'FatigueSession') -> ParisLawParams:
        """Get Paris law parameters from session (custom or derived)."""
        return session.get_paris_law()
