# app/services/corrosion_rate_service.py
"""
Batch auto-corrosion: fills each selected batch item's corrosion rate from its
scan. The rate itself comes from engine.corrosion.corrosion_rate, the same
function the single-run calc screen uses.
"""

from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import logging

from engine.corrosion.corrosion_rate import CorrosionRateUnavailable, auto_corrosion_rate

logger = logging.getLogger(__name__)


class CalculationStatus(Enum):
    SUCCESS = "success"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class CalculationResult:
    """Result of a single corrosion rate calculation."""
    status: CalculationStatus
    item_id: str
    filename: str
    
    # Success fields
    rate: Optional[float] = None
    t_min: Optional[float] = None
    nominal: Optional[float] = None
    calculated_rate: Optional[float] = None
    floored: bool = False
    floor_rate: Optional[float] = None
    
    # Skip/error fields
    reason: Optional[str] = None
    error: Optional[str] = None

    
    def to_dict(self) -> dict:
        """Convert to dictionary for UI consumption."""
        result = {
            'status': self.status.value,
            'file': self.filename,
            'item_id': self.item_id,
        }

        if self.status == CalculationStatus.SUCCESS:
            result.update({
                'rate': self.rate,
                't_min': self.t_min,
                'nominal': self.nominal,
                'calculated_rate': self.calculated_rate,
                'floored': self.floored,
                'floor_rate': self.floor_rate,
            })
            
        elif self.status == CalculationStatus.SKIPPED:
            result['reason'] = self.reason
        else:
            result['error'] = self.error
        return result


@dataclass 
class CalculationSummary:
    """Summary of batch calculation results."""
    success: List[CalculationResult]
    skipped: List[CalculationResult]
    errors: List[CalculationResult]
    
    @property
    def total(self) -> int:
        return len(self.success) + len(self.skipped) + len(self.errors)
    
    @property
    def success_count(self) -> int:
        return len(self.success)
    
    @property
    def skip_count(self) -> int:
        return len(self.skipped)
    
    @property
    def error_count(self) -> int:
        return len(self.errors)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for UI consumption."""
        return {
            'success': [r.to_dict() for r in self.success],
            'skipped': [r.to_dict() for r in self.skipped],
            'errors': [r.to_dict() for r in self.errors],
        }


class CorrosionCalculator:
    """
    Fills batch items' corrosion rates from their scans.

    Thread-safe, no UI dependencies.
    """

    def __init__(self, batch_service, datasets):
        """
        Initialize calculator with required services.
        
        Args:
            batch_service: Service for batch data access
            datasets: DatasetStore for grid data access
        """
        self.batch_service = batch_service
        self.datasets = datasets
    
    def calculate_for_item(
        self, 
        batch_id: str, 
        item_id: str, 
        item: dict
    ) -> CalculationResult:
        """
        Calculate corrosion rate for a single batch item.
        
        Args:
            batch_id: Batch session ID
            item_id: Item ID within batch
            item: Item data dict (must include 'filename', 'dataset_id', 'status')
        
        Returns:
            CalculationResult with status and data
        """
        filename = item.get('filename', 'unknown')
        
        try:
            # Get item's current inputs/preset
            preset = self.batch_service.get_item_inputs(batch_id, item_id)

            dataset_id = item.get('dataset_id')
            dataset = self.datasets.get(dataset_id) if dataset_id else None
            if not dataset or dataset.df is None:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason='Could not load grid data'
                )

            try:
                rate = auto_corrosion_rate(dataset.df.iloc[:, 1:].values.tolist(), preset)
            except CorrosionRateUnavailable as e:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason=str(e)
                )

            # Apply update to batch item
            self._apply_calculated_rate(batch_id, item_id, item, preset, rate.rate)

            logger.debug(f"Calculated rate for {filename}: {rate.calculated_rate:.4f} mm/yr")

            return CalculationResult(
                status=CalculationStatus.SUCCESS,
                item_id=item_id,
                filename=filename,
                rate=rate.rate,
                t_min=rate.t_min_mm,
                nominal=rate.nominal_mm,
                calculated_rate=rate.calculated_rate,
                floored=rate.floored,
                floor_rate=rate.floor_rate
            )

        except Exception as e:
            logger.error(f"Calculation error for {filename}: {e}")
            return CalculationResult(
                status=CalculationStatus.ERROR,
                item_id=item_id,
                filename=filename,
                error=str(e)
            )
    
    def calculate_for_items(
        self,
        batch_id: str,
        item_ids: List[str],
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> CalculationSummary:
        """
        Calculate corrosion rates for multiple items.
        
        Args:
            batch_id: Batch session ID
            item_ids: List of item IDs to process
            progress_callback: Optional callback(completed, total, filename)
        
        Returns:
            CalculationSummary with all results
        """
        batch = self.batch_service.get_batch_session(batch_id)
        if not batch:
            logger.error(f"Batch {batch_id} not found")
            return CalculationSummary([], [], [])
        
        # Build item lookup
        items_by_id = {item['id']: item for item in batch.get('items', [])}
        
        results = CalculationSummary([], [], [])
        total = len(item_ids)
        
        for idx, item_id in enumerate(item_ids):
            item = items_by_id.get(item_id)
            if not item:
                continue
            
            # Calculate
            result = self.calculate_for_item(batch_id, item_id, item)
            
            # Categorize result
            if result.status == CalculationStatus.SUCCESS:
                results.success.append(result)
            elif result.status == CalculationStatus.SKIPPED:
                results.skipped.append(result)
            else:
                results.errors.append(result)
            
            # Progress callback
            if progress_callback:
                progress_callback(idx + 1, total, item.get('filename', 'unknown'))
        
        logger.info(
            f"Calculation complete: {results.success_count} success, "
            f"{results.skip_count} skipped, {results.error_count} errors"
        )
        
        return results
    
    def _apply_calculated_rate(
        self,
        batch_id: str,
        item_id: str,
        item: dict,
        preset: dict,
        calculated_rate: float
    ) -> None:
        """Apply calculated rate to batch item."""
        updates = {
            'corrosion_rate_lml_mm_per_yr': calculated_rate
        }
        
        # Mark as modified if from a preset
        if preset.get('config_base_model'):
            updates['config_is_modified'] = True
            base_display = preset.get('config_display', 'Custom').replace(' [Modified]', '')
            updates['config_display'] = f"{base_display} [Modified]"
        
        # Update item inputs
        self.batch_service.update_item_inputs(batch_id, item_id, updates)
        
        # Reset status to pending if was complete/error
        if item.get('status') in ['complete', 'error']:
            self.batch_service.update_item_status(batch_id, item_id, 'pending')
