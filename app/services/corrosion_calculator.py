# app/services/corrosion_calculator.py
"""
Corrosion rate calculation service.
Pure business logic - no UI dependencies, fully testable.
"""

import numpy as np
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import logging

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

# @dataclass
# class CalculationResult:
#     """Result of a single corrosion rate calculation."""
#     status: CalculationStatus
#     item_id: str
#     filename: str
    
#     # Success fields
#     rate: Optional[float] = None
#     t_min: Optional[float] = None
#     nominal: Optional[float] = None
    
#     # Skip/error fields
#     reason: Optional[str] = None
#     error: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for UI consumption."""
        result = {
            'status': self.status.value,
            'file': self.filename,
            'item_id': self.item_id,
        }
        # if self.status == CalculationStatus.SUCCESS:
        #     result.update({
        #         'rate': self.rate,
        #         't_min': self.t_min,
        #         'nominal': self.nominal,
        #     })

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
    Calculates corrosion rates from grid thickness data.
    
    Formula: rate = (nominal_wall - min_measured) / years_in_service
    
    Thread-safe, no UI dependencies.
    """
    
    # Realistic thickness bounds (mm)
    MIN_REALISTIC_THICKNESS = 0.1
    MAX_REALISTIC_THICKNESS = 100.0
    
    # Minimum corrosion rates by pipe type (mm/yr)
    FLOOR_RATES = {
        'Main Tube': 0.201,
        'Choke/Kill Line': 0.231,
        'Booster Line': 0.285,
    }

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
            
            # Validate years in service
            years_service = preset.get('years_service', 0)
            if not years_service or years_service <= 0:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason='Years in service is 0 or not set'
                )
            
            # Validate nominal wall thickness
            nominal_wall_in = preset.get('nominal_wall_in', 0)
            if not nominal_wall_in or nominal_wall_in <= 0:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason='Nominal wall thickness not set'
                )
            
            nominal_wall_mm = nominal_wall_in * 25.4  # Convert to mm
            
            # Load grid data
            dataset_id = item.get('dataset_id')
            if not dataset_id:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason='No grid data found'
                )
            
            dataset = self.datasets.get(dataset_id)
            if not dataset or dataset.df is None:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason='Could not load grid data'
                )
            
            # Extract and filter grid values
            min_filter = preset.get('minimum_real_value_mm', 0)
            valid_values, filter_stats = self._extract_valid_values(
                dataset.df, 
                min_filter
            )
            
            if not valid_values:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason=(
                        f'No valid grid values (checked {filter_stats["total"]} cells, '
                        f'filtered {filter_stats["sentinel"]} sentinel + '
                        f'{filter_stats["below_min"]} below minimum)'
                    )
                )
            
            # Calculate corrosion rate
            t_min_measured = min(valid_values)
            calculated_rate = (nominal_wall_mm - t_min_measured) / years_service
            
            # Validate positive rate
            if calculated_rate < 0:
                return CalculationResult(
                    status=CalculationStatus.SKIPPED,
                    item_id=item_id,
                    filename=filename,
                    reason=(
                        f'Negative corrosion rate '
                        f'(min thickness {t_min_measured:.3f} > nominal {nominal_wall_mm:.3f})'
                    )
                )
            
            # Apply update to batch item
            # self._apply_calculated_rate(batch_id, item_id, item, preset, calculated_rate)
            pipe_type = preset.get('pipe_type', '')
            floor_rate = self.FLOOR_RATES.get(pipe_type, 0)
            floored = calculated_rate < floor_rate
            final_rate = max(calculated_rate, floor_rate)
            
            # Apply update to batch item
            self._apply_calculated_rate(batch_id, item_id, item, preset, final_rate)
            
            logger.debug(f"Calculated rate for {filename}: {calculated_rate:.4f} mm/yr")
            
            # return CalculationResult(
            #     status=CalculationStatus.SUCCESS,
            #     item_id=item_id,
            #     filename=filename,
            #     rate=calculated_rate,
            #     t_min=t_min_measured,
            #     nominal=nominal_wall_mm
            # )
            return CalculationResult(
                status=CalculationStatus.SUCCESS,
                item_id=item_id,
                filename=filename,
                rate=final_rate,
                t_min=t_min_measured,
                nominal=nominal_wall_mm,
                calculated_rate=calculated_rate,
                floored=floored,
                floor_rate=floor_rate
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
    
    def _extract_valid_values(
        self, 
        df, 
        min_filter: Optional[float]
    ) -> tuple[List[float], Dict[str, int]]:
        """
        Extract valid thickness values from dataframe.
        
        Returns:
            Tuple of (valid_values_list, filter_statistics_dict)
        """
        # Skip first column (usually labels)
        grid = df.iloc[:, 1:].values
        
        valid_values = []
        stats = {
            'total': 0,
            'sentinel': 0,
            'below_min': 0,
        }
        
        for val in grid.flat:
            # Skip None/NaN
            if val is None or (isinstance(val, float) and np.isnan(val)):
                continue
            
            try:
                float_val = float(val)
                stats['total'] += 1
                
                # Filter unrealistic values (sentinel/error values)
                if float_val < self.MIN_REALISTIC_THICKNESS or float_val > self.MAX_REALISTIC_THICKNESS:
                    stats['sentinel'] += 1
                    continue
                
                # Apply minimum filter if set
                if min_filter and min_filter > 0 and float_val < min_filter:
                    stats['below_min'] += 1
                    continue
                
                valid_values.append(float_val)
                
            except (ValueError, TypeError):
                continue
        
        return valid_values, stats
    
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
            'corrosion_rate_lml_mm_per_yr': round(calculated_rate, 3)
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