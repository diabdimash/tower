# # app/screens/fatigue/single/handlers.py
# """Event handlers for single fatigue analysis screen."""

# import logging
# from typing import Optional, TYPE_CHECKING
# from pathlib import Path
# from datetime import datetime
# from nicegui import ui, run

# if TYPE_CHECKING:
#     from app.app_context import AppContext
#     from .state import FatigueSingleState

# from app.services.fatigue.types import (
#     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
#     LoadingCondition, AnalysisControl, Environment, CathodicProtection,
#     BS7910Version, InitialCrack, CrackLocation, WeldType, Zone,
#     JointDefinition, ResultWithHistory, ResultHistory
# )

# logger = logging.getLogger(__name__)


# class FatigueSingleHandlers:
#     """
#     Centralized event handlers for single fatigue analysis screen.
    
#     Features:
#     - Auto-save with debouncing
#     - Result persistence
#     - Chart updates
#     """
    
#     AUTOSAVE_DELAY_MS = 800  # Debounce delay for auto-save
    
#     def __init__(self, ctx: 'AppContext', state: 'FatigueSingleState'):
#         self.ctx = ctx
#         self.state = state
#         self._autosave_timer: Optional[ui.timer] = None
#         self._save_indicator_timer: Optional[ui.timer] = None
    
#     # =======================================================================
#     # AUTO-SAVE MECHANISM
#     # =======================================================================
    
#     def _schedule_autosave(self):
#         """Schedule an auto-save with debouncing."""
#         # Cancel existing timer
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
        
#         # Show "saving..." indicator
#         self.state.save_status = 'saving'
#         self._refresh_toolbar()
        
#         # Schedule new save
#         self._autosave_timer = ui.timer(
#             self.AUTOSAVE_DELAY_MS / 1000,
#             self._perform_autosave,
#             once=True
#         )

#     def _perform_autosave(self):
#         """Actually save to database."""
#         if not self.state.is_dirty:
#             self.state.save_status = 'idle'
#             return
        
#         if not self.state.session_id:
#             logger.warning("Auto-save skipped: no session_id")
#             self.state.save_status = 'idle'
#             return
        
#         try:
#             dirty = self.state.dirty_fields
#             logger.debug(f"Auto-save: dirty fields = {dirty}")
            
#             if 'config' in dirty:
#                 self.ctx.fatigue_engine.service.update_session_config(
#                     self.state.session_id,
#                     self.state.config
#                 )
#                 logger.debug(f"Auto-saved config for session {self.state.session_id}")
            
#             if 'joint' in dirty and self.state.joint_db_id:
#                 self.ctx.fatigue_engine.service.update_joint(
#                     self.state.joint_db_id,
#                     self.state.joint
#                 )
#                 logger.debug(f"Auto-saved joint {self.state.joint_db_id}")
            
#             # Success
#             self.state.clear_dirty()
#             self.state.save_status = 'saved'
#             self.state.save_error = None
#             self.state.last_saved_at = datetime.now().strftime('%H:%M:%S')
            
#             # Reset to idle after 2 seconds
#             ui.timer(2.0, lambda: self._reset_save_status(), once=True)
            
#         except Exception as e:
#             logger.error(f"Auto-save failed: {e}", exc_info=True)
#             self.state.save_status = 'error'
#             self.state.save_error = str(e)
#             ui.notify(f"! Save failed: {e}", type='warning', timeout=5000)
        
#         finally:
#             self._refresh_toolbar()

#     def _reset_save_status(self):
#         """Reset save status to idle after showing 'saved'."""
#         if self.state.save_status == 'saved':
#             self.state.save_status = 'idle'
#             self._refresh_toolbar()

#     def retry_save(self):
#         """Manually retry failed save."""
#         if self.state.save_status == 'error':
#             self.state.save_status = 'saving'
#             self._refresh_toolbar()
#             self._perform_autosave()
    
#     def _show_save_indicator(self):
#         """Show brief 'Saved' indicator."""
#         # Update toolbar if available
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'show_saved'):
#             toolbar.show_saved()
    
#     def _flush_autosave(self):
#         """Force immediate save (call before calculation)."""
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
#             self._autosave_timer = None
        
#         if self.state.is_dirty:
#             self._perform_autosave()
    
#     # =======================================================================
#     # GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_geometry_change(self, field: str, value):
#         """Handle geometry input change."""
#         if self.state.config is None:
#             return
        
#         # Ensure value is float
#         if isinstance(value, (list, tuple)):
#             value = float(value[0]) if value else 0.0
#         else:
#             value = float(value)
        
#         geom = self.state.config.geometry
#         if field == 'outer_diameter_mm':
#             self.state.config.geometry = PipeGeometry(value, geom.wall_thickness_mm)
#         elif field == 'wall_thickness_mm':
#             self.state.config.geometry = PipeGeometry(geom.outer_diameter_mm, value)
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # MATERIAL HANDLERS
#     # =======================================================================
    
#     def on_material_change(self, weld_type: str, field: str, value):
#         """Handle material property change."""
#         if self.state.config is None:
#             return
        
#         # Ensure value is float
#         if isinstance(value, (list, tuple)):
#             value = float(value[0]) if value else 0.0
#         else:
#             value = float(value)
        
#         if weld_type == 'pipe_pipe':
#             mat = self.state.config.material_pipe_pipe
#         else:
#             mat = self.state.config.material_pipe_flange
        
#         # Create new MaterialProperties with updated field
#         new_mat = MaterialProperties(
#             yield_strength_mpa=value if field == 'yield_strength_mpa' else mat.yield_strength_mpa,
#             ultimate_strength_mpa=value if field == 'ultimate_strength_mpa' else mat.ultimate_strength_mpa,
#             elastic_modulus_mpa=value if field == 'elastic_modulus_mpa' else mat.elastic_modulus_mpa,
#             poisson_ratio=value if field == 'poisson_ratio' else mat.poisson_ratio,
#             ctod_mm=value if field == 'ctod_mm' else mat.ctod_mm,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.material_pipe_pipe = new_mat
#         else:
#             self.state.config.material_pipe_flange = new_mat
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # SCF HANDLERS
#     # =======================================================================
    
#     def on_scf_change(self, weld_type: str, field: str, value: float):
#         """Handle SCF change."""
#         if self.state.config is None:
#             return
        
#         if weld_type == 'pipe_pipe':
#             scf = self.state.config.scf_pipe_pipe
#         else:
#             scf = self.state.config.scf_pipe_flange
        
#         new_scf = SCFValues(
#             ktm=value if field == 'ktm' else scf.ktm,
#             ktb=value if field == 'ktb' else scf.ktb,
#             ksr=value if field == 'ksr' else scf.ksr,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.scf_pipe_pipe = new_scf
#         else:
#             self.state.config.scf_pipe_flange = new_scf
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # ENVIRONMENT HANDLERS
#     # =======================================================================
    
#     def on_environment_change(self, value: str):
#         """Handle environment change."""
#         if self.state.config is None:
#             return
        
#         self.state.config.environment = Environment.from_string(value)
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     def on_cathodic_change(self, value: str):
#         """Handle cathodic protection change."""
#         if self.state.config is None:
#             return
        
#         self.state.config.cathodic_protection = CathodicProtection.from_string(value)
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     def on_in_weld_change(self, value: bool):
#         """Handle in-weld setting change."""
#         if self.state.config is None:
#             return
        
#         self.state.config.in_weld = value
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # WELD GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_weld_geometry_change(self, field: str, value: float):
#         """Handle weld geometry change."""
#         if self.state.config is None:
#             return
        
#         wg = self.state.config.weld_geometry
#         self.state.config.weld_geometry = WeldGeometry(
#             attachment_length_mm=value if field == 'attachment_length_mm' else wg.attachment_length_mm,
#             hi_low_mm=value if field == 'hi_low_mm' else wg.hi_low_mm,
#             wt_tolerance_percent=value if field == 'wt_tolerance_percent' else wg.wt_tolerance_percent,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # CRACK HANDLERS
#     # =======================================================================
    
#     def on_crack_change(self, field: str, value):
#         """Handle crack parameter change."""
#         if self.state.joint is None:
#             # Create default joint if none exists
#             self.state.joint = JointDefinition(
#                 joint_id='J001',
#                 weld_type=WeldType.PIPE_PIPE,
#                 crack_location=CrackLocation.EXTERNAL,
#                 zone=Zone.A,
#                 initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#             )
        
#         crack = self.state.joint.initial_crack
        
#         if field == 'depth_mm':
#             self.state.joint.initial_crack = InitialCrack(
#                 depth_mm=value,
#                 half_length_mm=crack.half_length_mm,
#                 embedment_mm=crack.embedment_mm
#             )
#         elif field == 'half_length_mm':
#             self.state.joint.initial_crack = InitialCrack(
#                 depth_mm=crack.depth_mm,
#                 half_length_mm=value,
#                 embedment_mm=crack.embedment_mm
#             )
#         elif field == 'length_mm':  # Full 2c
#             self.state.joint.initial_crack = InitialCrack(
#                 depth_mm=crack.depth_mm,
#                 half_length_mm=value / 2,
#                 embedment_mm=crack.embedment_mm
#             )
#         elif field == 'embedment_mm':
#             self.state.joint.initial_crack = InitialCrack(
#                 depth_mm=crack.depth_mm,
#                 half_length_mm=crack.half_length_mm,
#                 embedment_mm=value
#             )
#         elif field == 'crack_location':
#             self.state.joint.crack_location = CrackLocation.from_string(value)
#         elif field == 'weld_type':
#             self.state.joint.weld_type = WeldType.from_string(value)
#         elif field == 'zone':
#             self.state.joint.zone = Zone.from_string(value)
        
#         self.state.mark_dirty('joint')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # CONTROL HANDLERS
#     # =======================================================================
    
#     def on_control_change(self, field: str, value):
#         """Handle analysis control change."""
#         if self.state.config is None:
#             return
        
#         ctrl = self.state.config.analysis_control
        
#         self.state.config.analysis_control = AnalysisControl(
#             n_blocks=value if field == 'n_blocks' else ctrl.n_blocks,
#             n_increments=value if field == 'n_increments' else ctrl.n_increments,
#             max_years=value if field == 'max_years' else ctrl.max_years,
#             bs7910_version=BS7910Version(value) if field == 'bs7910_version' else ctrl.bs7910_version,
#             store_history=value if field == 'store_history' else ctrl.store_history,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # HISTOGRAM HANDLERS
#     # =======================================================================
    
#     def on_histogram_path_change(self, path: str):
#         """Handle histogram path change."""
#         old_path = self.state.histogram_path
#         self.state.histogram_path = path
        
#         if self.state.config:
#             self.state.config.histogram_dataset_id = path
        
#         # If path changed and we had a snapshot, it's now stale
#         # (new snapshot will be created on next calculate)
#         if old_path and old_path != path:
#             logger.info(f"Histogram path changed from {old_path} to {path}, snapshot will be updated on calculate")
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
        
#         # Update depth selector if available
#         self._update_depth_options()
        
#         # Update toolbar
#         self._refresh_toolbar()
    
#     def on_histogram_validation(self, is_valid: bool, message: str):
#         """Handle histogram validation result."""
#         self.state.histogram_valid = is_valid
#         self.state.histogram_error = None if is_valid else message
    
#     def on_depth_change(self, depth_ft: int):
#         """Handle water depth change."""
#         if self.state.config:
#             self.state.config.water_depth_ft = float(depth_ft)
#             self.state.mark_dirty('config')
#             self._schedule_autosave()
#             self._refresh_toolbar()
    
#     def _update_depth_options(self):
#         """Update depth selector with available depths."""
#         depth_select = self.state.components.get('depth_select')
#         if not depth_select:
#             return
        
#         if self.state.histogram_path:
#             try:
#                 available = self.ctx.fatigue_engine._histogram_loader.get_available_depths(
#                     Path(self.state.histogram_path)
#                 )
#                 if available:
#                     depth_select.options = available
#                     # Keep current value if valid, otherwise use first
#                     current = int(self.state.config.water_depth_ft) if self.state.config else 5000
#                     if current not in available:
#                         depth_select.value = available[0]
#                         self.on_depth_change(available[0])
#             except Exception as e:
#                 logger.warning(f"Failed to get depths: {e}")
    
#     # =======================================================================
#     # CALCULATION
#     # =======================================================================
    
#     async def on_calculate(self):
#         """Run fatigue analysis."""
#         if not self.state.can_calculate:
#             ui.notify("Cannot calculate - check inputs", type='warning')
#             return
        
#         # Flush any pending saves
#         self._flush_autosave()
        
#         # Compute inputs hash BEFORE calculation
#         from app.services.fatigue.types import compute_inputs_hash
#         inputs_hash = compute_inputs_hash(self.state.config, self.state.joint)
        
#         # Start calculation
#         self.state.start_calculation()
#         self._refresh_toolbar()
        
#         try:
#             # Ensure histogram is snapshotted
#             if self.state.histogram and self.state.histogram_path:
#                 if not self.ctx.fatigue_engine.service.has_histogram_snapshot(self.state.session_id):
#                     self.state.update_progress(0.05, "Saving histogram snapshot...")
#                     self.ctx.fatigue_engine.service.snapshot_histogram(
#                         session_id=self.state.session_id,
#                         histogram=self.state.histogram,
#                         source_path=self.state.histogram_path,
#                         water_depth_ft=self.state.config.water_depth_ft
#                     )
#                     logger.info(f"Created histogram snapshot for session {self.state.session_id}")
            
#             # Ensure we have a joint
#             if self.state.joint is None:
#                 from app.services.fatigue.types import JointDefinition, WeldType, CrackLocation, Zone, InitialCrack
#                 self.state.joint = JointDefinition(
#                     joint_id='J001',
#                     weld_type=WeldType.PIPE_PIPE,
#                     crack_location=CrackLocation.EXTERNAL,
#                     zone=Zone.A,
#                     initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#                 )
            
#             # If no joint in DB, create one
#             if not self.state.joint_db_id:
#                 self.state.joint_db_id = self.ctx.fatigue_engine.service.add_joint(
#                     self.state.session_id,
#                     self.state.joint
#                 )
            
#             self.state.update_progress(0.1, "Running analysis...")
            
#             # Progress callback
#             def progress_cb(progress: float, message: str):
#                 self.state.update_progress(0.1 + progress * 0.8, message)
#                 self._refresh_toolbar()
            
#             # Run analysis
#             from nicegui import run
#             result = await run.io_bound(
#                 self.ctx.fatigue_engine.service.run_single_analysis,
#                 self.state.session_id,
#                 self.state.joint_db_id,
#                 progress_cb
#             )
            
#             # Store inputs hash
#             self.ctx.fatigue_engine.service.store_inputs_hash(
#                 self.state.joint_db_id, 
#                 inputs_hash
#             )
#             self.state.set_calc_hash(inputs_hash)
            
#             # Get result with history
#             result_with_history = self.ctx.fatigue_engine.service.get_result_with_history(
#                 self.state.joint_db_id
#             )
            
#             if result_with_history:
#                 self.state.set_result(result_with_history)
#                 self._update_charts_with_result(result_with_history)
#                 ui.notify(
#                     f"Analysis complete: {result_with_history.remaining_life_years:.1f} years",
#                     type='positive'
#                 )
#             else:
#                 self.state.set_result(self._convert_result(result))
#                 ui.notify("Analysis complete", type='positive')
            
#         except Exception as e:
#             logger.error(f"Calculation failed: {e}", exc_info=True)
#             self.state.set_error(str(e))
#             ui.notify(f"Calculation failed: {e}", type='negative')
        
#         finally:
#             self.state.finish_calculation()
#             self._refresh_toolbar()
#             self._refresh_summary()

#     def _convert_result(self, result) -> ResultWithHistory:
#         """Convert CrackGrowthResult to ResultWithHistory."""
#         history = ResultHistory()
#         if result.history and len(result.history) > 0:
#             history = ResultHistory.from_crack_growth_history(result.history)
        
#         return ResultWithHistory(
#             remaining_life_years=result.remaining_life_years,
#             failure_mode=result.failure_mode.value,
#             final_a_mm=result.final_a_mm,
#             final_2c_mm=result.final_2c_mm,
#             final_Lr=result.final_Lr,
#             final_Kr=result.final_Kr,
#             cycles_to_failure=result.cycles_to_failure,
#             histogram_loops=result.histogram_loops,
#             a_over_B=result.a_over_B,
#             a_over_2c=result.a_over_2c,
#             kmat_mpa_sqrt_m=result.kmat_mpa_sqrt_m,
#             history=history,
#             calculated_at=result.completed_at,
#             calculation_time_seconds=result.calculation_time_seconds,
#         )
    
#     # =======================================================================
#     # CHART UPDATES
#     # =======================================================================
    
#     def _update_charts_with_result(self, result: ResultWithHistory):
#         """Update all charts with result data."""
#         try:
#             history = result.history
            
#             # Crack growth chart
#             chart = self.state.components.get('crack_growth_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'a_mm': history.a_mm,
#                     'two_c_mm': history.two_c_mm,
#                 })
            
#             # FAD chart
#             chart = self.state.components.get('fad_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(None, result, {
#                     'Lr': history.Lr,
#                     'Kr': history.Kr,
#                 })
            
#             # Delta K chart
#             chart = self.state.components.get('delta_k_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'delta_K': history.delta_K,
#                 })
            
#             # Histogram chart - update if we have histogram loaded
#             if self.state.histogram:
#                 chart = self.state.components.get('histogram_chart')
#                 if chart and hasattr(chart, 'update'):
#                     chart.update(self.state.histogram)
            
#             # Summary card
#             self._refresh_summary()
            
#         except Exception as e:
#             logger.error(f"Error updating charts: {e}")
    
#     # =======================================================================
#     # UI REFRESH HELPERS
#     # =======================================================================
    
#     def _refresh_toolbar(self):
#         """Refresh toolbar state."""
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'refresh'):
#             toolbar.refresh()
    
#     def _refresh_summary(self):
#         """Refresh summary card."""
#         summary = self.state.components.get('summary_card')
#         if summary and hasattr(summary, 'refresh'):
#             summary.refresh()
    
#     # =======================================================================
#     # EXPORT
#     # =======================================================================
    
#     async def on_export_results(self):
#         """Export results to file."""
#         if not self.state.has_result:
#             ui.notify("No results to export", type='warning')
#             return
        
#         try:
#             import tempfile
#             import json
            
#             result = self.state.result
#             export_data = {
#                 'session_id': self.state.session_id,
#                 'session_name': self.state.session_name,
#                 'joint': self.state.joint.to_dict() if self.state.joint else None,
#                 'result': result.to_dict() if result else None,
#                 'config': self.state.config.to_dict() if self.state.config else None,
#             }
            
#             with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
#                 json.dump(export_data, f, indent=2)
#                 ui.download(f.name, f'fatigue_result_{self.state.session_id[:8]}.json')
            
#             ui.notify("Results exported", type='positive')
            
#         except Exception as e:
#             logger.error(f"Export failed: {e}")
#             ui.notify(f"Export failed: {e}", type='negative')


#     # =======================================================================
#     # PANEL EXPANSION HANDLERS
#     # =======================================================================

#     def on_panel_expand(self, panel_name: str, expanded: bool):
#         """Handle panel expansion state change."""
#         self.state.expanded_panels[panel_name] = expanded







# # app/screens/fatigue/single/handlers.py
# """Event handlers for single fatigue analysis screen."""

# import logging
# from typing import Optional, TYPE_CHECKING
# from pathlib import Path
# from datetime import datetime
# from nicegui import ui, run

# if TYPE_CHECKING:
#     from app.app_context import AppContext
#     from .state import FatigueSingleState

# from app.services.fatigue.types import (
#     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
#     LoadingCondition, AnalysisControl, Environment, CathodicProtection,
#     BS7910Version, InitialCrack, CrackLocation, WeldType, Zone,
#     JointDefinition, ResultWithHistory, ResultHistory
# )

# from app.screens.fatigue.shared.ui_rules import (
#     compute_ui_state, UIFieldsState, get_active_tab_index
# )

# logger = logging.getLogger(__name__)


# class FatigueSingleHandlers:
#     """
#     Centralized event handlers for single fatigue analysis screen.
    
#     Features:
#     - Auto-save with debouncing
#     - Result persistence
#     - Chart updates
#     """
    
#     AUTOSAVE_DELAY_MS = 800  # Debounce delay for auto-save
    
#     def __init__(self, ctx: 'AppContext', state: 'FatigueSingleState'):
#         self.ctx = ctx
#         self.state = state
#         self._autosave_timer: Optional[ui.timer] = None
#         self._save_indicator_timer: Optional[ui.timer] = None
#         self.ui_fields_state: Optional[UIFieldsState] = None
#         self._ui_updating: bool = False
#     # =======================================================================
#     # VALUE EXTRACTION HELPER
#     # =======================================================================
    
#     def _extract_value(self, value, as_type=float):
#         """
#         Extract value from NiceGUI event args.
        
#         Handles both direct values and e.args format (list/tuple).
#         """
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if value is None:
#             return None
        
#         if as_type == float:
#             return float(value)
#         elif as_type == int:
#             return int(value)
#         elif as_type == bool:
#             return bool(value)
#         elif as_type == str:
#             return str(value)
#         return value
    
#     # =======================================================================
#     # AUTO-SAVE MECHANISM
#     # =======================================================================
    
#     def _schedule_autosave(self):
#         """Schedule an auto-save with debouncing."""
#         # Cancel existing timer
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
        
#         # Show "saving..." indicator
#         self.state.save_status = 'saving'
#         self._refresh_toolbar()
        
#         # Schedule new save
#         self._autosave_timer = ui.timer(
#             self.AUTOSAVE_DELAY_MS / 1000,
#             self._perform_autosave,
#             once=True
#         )

#     def _perform_autosave(self):
#         """Actually save to database."""
#         if not self.state.is_dirty:
#             self.state.save_status = 'idle'
#             return
        
#         if not self.state.session_id:
#             logger.warning("Auto-save skipped: no session_id")
#             self.state.save_status = 'idle'
#             return
        
#         try:
#             dirty = self.state.dirty_fields
#             logger.debug(f"Auto-save: dirty fields = {dirty}")
            
#             if 'config' in dirty:
#                 self.ctx.fatigue_engine.service.update_session_config(
#                     self.state.session_id,
#                     self.state.config
#                 )
#                 logger.debug(f"Auto-saved config for session {self.state.session_id}")
            
#             if 'joint' in dirty and self.state.joint_db_id:
#                 self.ctx.fatigue_engine.service.update_joint(
#                     self.state.joint_db_id,
#                     self.state.joint
#                 )
#                 logger.debug(f"Auto-saved joint {self.state.joint_db_id}")
            
#             # Success
#             self.state.clear_dirty()
#             self.state.save_status = 'saved'
#             self.state.save_error = None
#             self.state.last_saved_at = datetime.now().strftime('%H:%M:%S')
            
#             # Reset to idle after 2 seconds
#             ui.timer(2.0, lambda: self._reset_save_status(), once=True)
            
#         except Exception as e:
#             logger.error(f"Auto-save failed: {e}", exc_info=True)
#             self.state.save_status = 'error'
#             self.state.save_error = str(e)
#             ui.notify(f"! Save failed: {e}", type='warning', timeout=5000)
        
#         finally:
#             self._refresh_toolbar()

#     def _reset_save_status(self):
#         """Reset save status to idle after showing 'saved'."""
#         if self.state.save_status == 'saved':
#             self.state.save_status = 'idle'
#             self._refresh_toolbar()

#     def retry_save(self):
#         """Manually retry failed save."""
#         if self.state.save_status == 'error':
#             self.state.save_status = 'saving'
#             self._refresh_toolbar()
#             self._perform_autosave()
    
#     def _show_save_indicator(self):
#         """Show brief 'Saved' indicator."""
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'show_saved'):
#             toolbar.show_saved()
    
#     def _flush_autosave(self):
#         """Force immediate save (call before calculation)."""
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
#             self._autosave_timer = None
        
#         if self.state.is_dirty:
#             self._perform_autosave()
    
#     # =======================================================================
#     # GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_geometry_change(self, field: str, value):
#         """Handle geometry input change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
    
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         geom = self.state.config.geometry
#         if field == 'outer_diameter_mm':
#             self.state.config.geometry = PipeGeometry(value, geom.wall_thickness_mm)
#         elif field == 'wall_thickness_mm':
#             self.state.config.geometry = PipeGeometry(geom.outer_diameter_mm, value)
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_geometry_panel()
#         self._refresh_crack_panel()  # a/B ratio depends on wall thickness
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # MATERIAL HANDLERS
#     # =======================================================================
    
#     def on_material_change(self, weld_type: str, field: str, value):
#         """Handle material property change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         if weld_type == 'pipe_pipe':
#             mat = self.state.config.material_pipe_pipe
#         else:
#             mat = self.state.config.material_pipe_flange
        
#         # Create new MaterialProperties with updated field
#         new_mat = MaterialProperties(
#             yield_strength_mpa=value if field == 'yield_strength_mpa' else mat.yield_strength_mpa,
#             ultimate_strength_mpa=value if field == 'ultimate_strength_mpa' else mat.ultimate_strength_mpa,
#             elastic_modulus_mpa=value if field == 'elastic_modulus_mpa' else mat.elastic_modulus_mpa,
#             poisson_ratio=value if field == 'poisson_ratio' else mat.poisson_ratio,
#             ctod_mm=value if field == 'ctod_mm' else mat.ctod_mm,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.material_pipe_pipe = new_mat
#         else:
#             self.state.config.material_pipe_flange = new_mat
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_material_panel()
#         self._refresh_crack_panel()  # Active props display shows Kmat
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # SCF HANDLERS
#     # =======================================================================
    
#     def on_scf_change(self, weld_type: str, field: str, value):
#         """Handle SCF change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         if weld_type == 'pipe_pipe':
#             scf = self.state.config.scf_pipe_pipe
#         else:
#             scf = self.state.config.scf_pipe_flange
        
#         new_scf = SCFValues(
#             ktm=value if field == 'ktm' else scf.ktm,
#             ktb=value if field == 'ktb' else scf.ktb,
#             ksr=value if field == 'ksr' else scf.ksr,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.scf_pipe_pipe = new_scf
#         else:
#             self.state.config.scf_pipe_flange = new_scf
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_crack_panel()  # Active props display shows SCF
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # ENVIRONMENT HANDLERS (unified)
#     # =======================================================================
    
#     def on_environment_change(self, field: str, value):
#         """
#         Handle environment setting change.
        
#         Args:
#             field: One of 'environment', 'in_weld', 'cathodic_protection'
#             value: New value (may be e.args format)
#         """
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
        
#         if field == 'environment':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.config.environment = Environment.from_string(value)
        
#         elif field == 'in_weld':
#             value = self._extract_value(value, bool)
#             if value is not None:
#                 self.state.config.in_weld = value
        
#         elif field == 'cathodic_protection':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.config.cathodic_protection = CathodicProtection.from_string(value)
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
#         # if field == 'environment':
#         #     self._update_ui_for_selections()
    
#     # =======================================================================
#     # LOADING CONDITION HANDLERS (NEW)
#     # =======================================================================
    
#     def on_loading_change(self, field: str, value):
#         """
#         Handle loading condition change.
        
#         Args:
#             field: One of 'ref_membrane_ratio_pp', 'ref_membrane_ratio_pf', 'ref_bending_ratio'
#             value: New value (may be e.args format)
#         """
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         load = self.state.config.default_loading
        
#         # Create new LoadingCondition with updated field
#         self.state.config.default_loading = LoadingCondition(
#             membrane_stress_mpa=load.membrane_stress_mpa,
#             bending_stress_mpa=load.bending_stress_mpa,
#             ref_membrane_ratio_pp=value if field == 'ref_membrane_ratio_pp' else load.ref_membrane_ratio_pp,
#             ref_membrane_ratio_pf=value if field == 'ref_membrane_ratio_pf' else load.ref_membrane_ratio_pf,
#             ref_bending_ratio=value if field == 'ref_bending_ratio' else load.ref_bending_ratio,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_crack_panel()  # Active props display shows Pm0
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # WELD GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_weld_geometry_change(self, field: str, value):
#         """Handle weld geometry change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         wg = self.state.config.weld_geometry
#         self.state.config.weld_geometry = WeldGeometry(
#             attachment_length_mm=value if field == 'attachment_length_mm' else wg.attachment_length_mm,
#             hi_low_mm=value if field == 'hi_low_mm' else wg.hi_low_mm,
#             wt_tolerance_percent=value if field == 'wt_tolerance_percent' else wg.wt_tolerance_percent,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # CRACK HANDLERS
#     # =======================================================================
    
#     def on_crack_change(self, field: str, value):
#         """Handle crack parameter change."""
#         if self._ui_updating:  
#             return
#         if self.state.joint is None:
#             # Create default joint if none exists
#             self.state.joint = JointDefinition(
#                 joint_id='J001',
#                 weld_type=WeldType.PIPE_PIPE,
#                 crack_location=CrackLocation.EXTERNAL,
#                 zone=Zone.A,
#                 initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#             )
        
#         crack = self.state.joint.initial_crack
        
#         # Handle dimension fields
#         if field in ('depth_mm', 'half_length_mm', 'length_mm', 'two_c_mm', 'embedment_mm'):
#             value = self._extract_value(value, float)
#             if value is None:
#                 return
            
#             if field == 'depth_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=value,
#                     half_length_mm=crack.half_length_mm,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field == 'half_length_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=value,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field in ('length_mm', 'two_c_mm'):  # Full 2c
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=value / 2,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field == 'embedment_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=crack.half_length_mm,
#                     embedment_mm=value
#                 )
        
#         # Handle enum fields
#         elif field == 'crack_location':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.crack_location = CrackLocation.from_string(value)
        
#         elif field == 'weld_type':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.weld_type = WeldType.from_string(value)
        
#         elif field == 'zone':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.zone = Zone.from_string(value)
        
#         self.state.mark_dirty('joint')
#         self._schedule_autosave()
#         self._refresh_crack_panel()
#         self._refresh_toolbar()

#         # if field in ('weld_type', 'crack_location'):
#         #     self._update_ui_for_selections()
    
#     # =======================================================================
#     # CONTROL HANDLERS
#     # =======================================================================
    
#     def on_control_change(self, field: str, value):
#         """Handle analysis control change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:  
#             return
#         ctrl = self.state.config.analysis_control
        
#         # Extract value based on expected type
#         if field in ('n_blocks', 'n_increments', 'max_years', 'history_interval'):
#             value = self._extract_value(value, int)
#         elif field == 'bs7910_version':
#             value = self._extract_value(value, int)
#         elif field == 'store_history':
#             value = self._extract_value(value, bool)
#         else:
#             value = self._extract_value(value, float)
        
#         if value is None:
#             return
        
#         self.state.config.analysis_control = AnalysisControl(
#             n_blocks=value if field == 'n_blocks' else ctrl.n_blocks,
#             n_increments=value if field == 'n_increments' else ctrl.n_increments,
#             max_years=value if field == 'max_years' else ctrl.max_years,
#             bs7910_version=BS7910Version(value) if field == 'bs7910_version' else ctrl.bs7910_version,
#             store_history=value if field == 'store_history' else ctrl.store_history,
#             history_interval=value if field == 'history_interval' else ctrl.history_interval,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # HISTOGRAM HANDLERS
#     # =======================================================================
    
#     def on_histogram_path_change(self, path: str):
#         """Handle histogram path change."""
#         if self._ui_updating:  # <- ADD THIS
#             return
#         old_path = self.state.histogram_path
#         self.state.histogram_path = path
        
#         if self.state.config:
#             self.state.config.histogram_dataset_id = path
        
#         if old_path and old_path != path:
#             logger.info(f"Histogram path changed from {old_path} to {path}")
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._update_depth_options()
#         self._refresh_toolbar()
    
#     def on_histogram_validation(self, is_valid: bool, message: str):
#         """Handle histogram validation result."""
#         self.state.histogram_valid = is_valid
#         self.state.histogram_error = None if is_valid else message
    
#     def on_depth_change(self, depth_ft):
#         """Handle water depth change."""
#         if self._ui_updating:  # <- ADD THIS
#             return
    
#         depth_ft = self._extract_value(depth_ft, int)
#         if depth_ft is None:
#             return
        
#         if self.state.config:
#             self.state.config.water_depth_ft = float(depth_ft)
#             self.state.mark_dirty('config')
#             self._schedule_autosave()
#             self._refresh_toolbar()
    
#     def _update_depth_options(self):
#         """Update depth selector with available depths."""
#         depth_select = self.state.components.get('depth_select')
#         if not depth_select:
#             return
        
#         if self.state.histogram_path:
#             try:
#                 available = self.ctx.fatigue_engine._histogram_loader.get_available_depths(
#                     Path(self.state.histogram_path)
#                 )
#                 if available:
#                     depth_select.options = available
#                     current = int(self.state.config.water_depth_ft) if self.state.config else 5000
#                     if current not in available:
#                         depth_select.value = available[0]
#                         self.on_depth_change(available[0])
#             except Exception as e:
#                 logger.warning(f"Failed to get depths: {e}")
    
#     # =======================================================================
#     # CALCULATION
#     # =======================================================================
    
#     async def on_calculate(self):
#         """Run fatigue analysis."""
#         if not self.state.can_calculate:
#             ui.notify("Cannot calculate - check inputs", type='warning')
#             return
        
#         # Flush any pending saves
#         self._flush_autosave()
        
#         # Compute inputs hash BEFORE calculation
#         from app.services.fatigue.types import compute_inputs_hash
#         inputs_hash = compute_inputs_hash(self.state.config, self.state.joint)
        
#         # Start calculation
#         self.state.start_calculation()
#         self._refresh_toolbar()
        
#         try:
#             # Ensure histogram is snapshotted
#             if self.state.histogram and self.state.histogram_path:
#                 if not self.ctx.fatigue_engine.service.has_histogram_snapshot(self.state.session_id):
#                     self.state.update_progress(0.05, "Saving histogram snapshot...")
#                     self.ctx.fatigue_engine.service.snapshot_histogram(
#                         session_id=self.state.session_id,
#                         histogram=self.state.histogram,
#                         source_path=self.state.histogram_path,
#                         water_depth_ft=self.state.config.water_depth_ft
#                     )
#                     logger.info(f"Created histogram snapshot for session {self.state.session_id}")
            
#             # Ensure we have a joint
#             if self.state.joint is None:
#                 self.state.joint = JointDefinition(
#                     joint_id='J001',
#                     weld_type=WeldType.PIPE_PIPE,
#                     crack_location=CrackLocation.EXTERNAL,
#                     zone=Zone.A,
#                     initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#                 )
            
#             # If no joint in DB, create one
#             if not self.state.joint_db_id:
#                 self.state.joint_db_id = self.ctx.fatigue_engine.service.add_joint(
#                     self.state.session_id,
#                     self.state.joint
#                 )
            
#             self.state.update_progress(0.1, "Running analysis...")
            
#             # Progress callback
#             def progress_cb(progress: float, message: str):
#                 self.state.update_progress(0.1 + progress * 0.8, message)
#                 self._refresh_toolbar()
            
#             # Run analysis
#             result = await run.io_bound(
#                 self.ctx.fatigue_engine.service.run_single_analysis,
#                 self.state.session_id,
#                 self.state.joint_db_id,
#                 progress_cb
#             )
            
#             # Store inputs hash
#             self.ctx.fatigue_engine.service.store_inputs_hash(
#                 self.state.joint_db_id, 
#                 inputs_hash
#             )
#             self.state.set_calc_hash(inputs_hash)
            
#             # Get result with history
#             result_with_history = self.ctx.fatigue_engine.service.get_result_with_history(
#                 self.state.joint_db_id
#             )
            
#             if result_with_history:
#                 self.state.set_result(result_with_history)
#                 self._update_charts_with_result(result_with_history)
#                 ui.notify(
#                     f"Analysis complete: {result_with_history.remaining_life_years:.1f} years",
#                     type='positive'
#                 )
#             else:
#                 self.state.set_result(self._convert_result(result))
#                 ui.notify("Analysis complete", type='positive')
            
#         except Exception as e:
#             logger.error(f"Calculation failed: {e}", exc_info=True)
#             self.state.set_error(str(e))
#             ui.notify(f"Calculation failed: {e}", type='negative')
        
#         finally:
#             self.state.finish_calculation()
#             self._refresh_toolbar()
#             self._refresh_summary()

#     def _convert_result(self, result) -> ResultWithHistory:
#         """Convert CrackGrowthResult to ResultWithHistory."""
#         history = ResultHistory()
#         if result.history and len(result.history) > 0:
#             history = ResultHistory.from_crack_growth_history(result.history)
        
#         return ResultWithHistory(
#             remaining_life_years=result.remaining_life_years,
#             failure_mode=result.failure_mode.value,
#             final_a_mm=result.final_a_mm,
#             final_2c_mm=result.final_2c_mm,
#             final_Lr=result.final_Lr,
#             final_Kr=result.final_Kr,
#             cycles_to_failure=result.cycles_to_failure,
#             histogram_loops=result.histogram_loops,
#             a_over_B=result.a_over_B,
#             a_over_2c=result.a_over_2c,
#             kmat_mpa_sqrt_m=result.kmat_mpa_sqrt_m,
#             history=history,
#             calculated_at=result.completed_at,
#             calculation_time_seconds=result.calculation_time_seconds,
#         )
    
#     # =======================================================================
#     # CHART UPDATES
#     # =======================================================================
    
#     def _update_charts_with_result(self, result: ResultWithHistory):
#         """Update all charts with result data."""
#         try:
#             history = result.history
            
#             # Crack growth chart
#             chart = self.state.components.get('crack_growth_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'a_mm': history.a_mm,
#                     'two_c_mm': history.two_c_mm,
#                 })
            
#             # FAD chart
#             chart = self.state.components.get('fad_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(None, result, {
#                     'Lr': history.Lr,
#                     'Kr': history.Kr,
#                 })
            
#             # Delta K chart
#             chart = self.state.components.get('delta_k_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'delta_K': history.delta_K,
#                 })
            
#             # Histogram chart
#             if self.state.histogram:
#                 chart = self.state.components.get('histogram_chart')
#                 if chart and hasattr(chart, 'update'):
#                     chart.update(self.state.histogram)
            
#             # Summary card
#             self._refresh_summary()
            
#         except Exception as e:
#             logger.error(f"Error updating charts: {e}")
    
#     # =======================================================================
#     # UI REFRESH HELPERS
#     # =======================================================================
    
#     def _refresh_toolbar(self):
#         """Refresh toolbar state."""
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'refresh'):
#             toolbar.refresh()
    
#     def _refresh_summary(self):
#         """Refresh summary card."""
#         summary = self.state.components.get('summary_card')
#         if summary and hasattr(summary, 'refresh'):
#             summary.refresh()
    
#     def _refresh_geometry_panel(self):
#         """Refresh geometry panel calculated values."""
#         panel = self.state.components.get('geometry_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_material_panel(self):
#         """Refresh material panel calculated values."""
#         panel = self.state.components.get('material_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_crack_panel(self):
#         """Refresh crack panel (ratios and active props)."""
#         panel = self.state.components.get('crack_panel')
#         if panel:
#             if hasattr(panel, 'update_calculated'):
#                 panel.update_calculated()
#             if hasattr(panel, '_update_active_props_display'):
#                 panel._update_active_props_display()
    

#     # =======================================================================
#     # UI STATE MANAGEMENT
#     # =======================================================================
    
#     def _compute_ui_state(self):
#         '''Compute UI field states based on current selections.'''
#         if self.state.config is None or self.state.joint is None:
#             return
        
#         self.ui_fields_state = compute_ui_state(
#             weld_type=self.state.joint.weld_type,
#             crack_location=self.state.joint.crack_location,
#             environment=self.state.config.environment,
#             pp_yield=self.state.config.material_pipe_pipe.yield_strength_mpa,
#             pf_yield=self.state.config.material_pipe_flange.yield_strength_mpa,
#         )
    
#     # def _apply_ui_state(self):
#     #     '''Apply computed UI state to all components.'''
#     #     if self.ui_fields_state is None:
#     #         return
        
#     #     fs = self.ui_fields_state
        
#     #     # -----------------------------------------------------------------
#     #     # MATERIAL TABS
#     #     # -----------------------------------------------------------------
#     #     material_panel = self.state.components.get('material_panel')
#     #     if material_panel and hasattr(material_panel, 'set_active_tab'):
#     #         material_panel.set_active_tab(fs.active_tab_index)
#     #     if material_panel and hasattr(material_panel, 'set_tab_enabled'):
#     #         material_panel.set_tab_enabled(0, fs.material_pp_tab.enabled)
#     #         material_panel.set_tab_enabled(1, fs.material_pf_tab.enabled)
        
#     #     # -----------------------------------------------------------------
#     #     # SCF TABS
#     #     # -----------------------------------------------------------------
#     #     scf_panel = self.state.components.get('scf_panel')
#     #     if scf_panel and hasattr(scf_panel, 'set_active_tab'):
#     #         scf_panel.set_active_tab(fs.active_tab_index)
#     #     if scf_panel and hasattr(scf_panel, 'set_tab_enabled'):
#     #         scf_panel.set_tab_enabled(0, fs.scf_pp_tab.enabled)
#     #         scf_panel.set_tab_enabled(1, fs.scf_pf_tab.enabled)
        
#     #     # -----------------------------------------------------------------
#     #     # CRACK PANEL - Embedment field
#     #     # -----------------------------------------------------------------
#     #     crack_panel = self.state.components.get('crack_panel')
#     #     if crack_panel:
#     #         if hasattr(crack_panel, 'set_embedment_enabled'):
#     #             crack_panel.set_embedment_enabled(fs.embedment_p.enabled)
#     #         if hasattr(crack_panel, 'set_info_note'):
#     #             crack_panel.set_info_note(fs.crack_location_note)
#     #         if hasattr(crack_panel, 'set_active_material_note'):
#     #             crack_panel.set_active_material_note(fs.active_material_note)
        
#     #     # -----------------------------------------------------------------
#     #     # ENVIRONMENT PANEL - Cathodic protection
#     #     # -----------------------------------------------------------------
#     #     env_panel = self.state.components.get('environment_panel')
#     #     if env_panel and hasattr(env_panel, 'set_cathodic_enabled'):
#     #         env_panel.set_cathodic_enabled(fs.cathodic_protection.enabled)
        
#     #     # -----------------------------------------------------------------
#     #     # WELD PANEL - Attachment length  
#     #     # -----------------------------------------------------------------
#     #     # If you have a weld geometry panel with attachment length input
#     #     # weld_panel = self.state.components.get('weld_panel')
#     #     # if weld_panel and hasattr(weld_panel, 'set_attachment_length_enabled'):
#     #     #     weld_panel.set_attachment_length_enabled(fs.weld_attachment_length.enabled)
    
#     def _apply_ui_state(self):
#         '''Apply computed UI state to all components.'''
#         if self.ui_fields_state is None:
#             return
        
#         fs = self.ui_fields_state
#         is_pipe_pipe = fs.material_pp_tab.enabled  # True if PP is active
        
#         # -----------------------------------------------------------------
#         # MATERIAL PANEL - use set_active_weld_type
#         # -----------------------------------------------------------------
#         material_panel = self.state.components.get('material_panel')
#         if material_panel and hasattr(material_panel, 'set_active_weld_type'):
#             material_panel.set_active_weld_type(is_pipe_pipe)
        
#         # -----------------------------------------------------------------
#         # SCF PANEL - use set_active_weld_type
#         # -----------------------------------------------------------------
#         scf_panel = self.state.components.get('scf_panel')
#         if scf_panel and hasattr(scf_panel, 'set_active_weld_type'):
#             scf_panel.set_active_weld_type(is_pipe_pipe)
        
#         # -----------------------------------------------------------------
#         # CRACK PANEL - Embedment field
#         # -----------------------------------------------------------------
#         crack_panel = self.state.components.get('crack_panel')
#         if crack_panel and hasattr(crack_panel, 'set_embedment_enabled'):
#             crack_panel.set_embedment_enabled(fs.embedment_p.enabled)
        
#         # -----------------------------------------------------------------
#         # ENVIRONMENT PANEL - Cathodic protection
#         # -----------------------------------------------------------------
#         env_panel = self.state.components.get('environment_panel')
#         if env_panel and hasattr(env_panel, 'set_cathodic_enabled'):
#             env_panel.set_cathodic_enabled(fs.cathodic_protection.enabled)
            
#     # def _update_ui_for_selections(self):
#     #     '''Convenience method: compute and apply UI state.'''
#     #     self._compute_ui_state()
#     #     self._apply_ui_state()

#     def _update_ui_for_selections(self):
#         '''Convenience method: compute and apply UI state.'''
#         self._ui_updating = True  # <- SET FLAG
#         try:
#             self._compute_ui_state()
#             self._apply_ui_state()
#         finally:
#             self._ui_updating = False  # <- ALWAYS RESET

#     # =======================================================================
#     # EXPORT
#     # =======================================================================
    
#     async def on_export_results(self):
#         """Export results to file."""
#         if not self.state.has_result:
#             ui.notify("No results to export", type='warning')
#             return
        
#         try:
#             import tempfile
#             import json
            
#             result = self.state.result
#             export_data = {
#                 'session_id': self.state.session_id,
#                 'session_name': self.state.session_name,
#                 'joint': self.state.joint.to_dict() if self.state.joint else None,
#                 'result': result.to_dict() if result else None,
#                 'config': self.state.config.to_dict() if self.state.config else None,
#             }
            
#             with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
#                 json.dump(export_data, f, indent=2)
#                 ui.download(f.name, f'fatigue_result_{self.state.session_id[:8]}.json')
            
#             ui.notify("Results exported", type='positive')
            
#         except Exception as e:
#             logger.error(f"Export failed: {e}")
#             ui.notify(f"Export failed: {e}", type='negative')

#     # =======================================================================
#     # PANEL EXPANSION HANDLERS
#     # =======================================================================

#     def on_panel_expand(self, panel_name: str, expanded: bool):
#         """Handle panel expansion state change."""
#         # Handle e.args format
#         if isinstance(expanded, (list, tuple)):
#             expanded = expanded[0] if expanded else False
#         self.state.expanded_panels[panel_name] = bool(expanded)



# # app/screens/fatigue/single/handlers.py
# """Event handlers for single fatigue analysis screen."""

# import logging
# from typing import Optional, TYPE_CHECKING
# from pathlib import Path
# from datetime import datetime
# from nicegui import ui, run

# if TYPE_CHECKING:
#     from app.app_context import AppContext
#     from .state import FatigueSingleState

# from app.services.fatigue.types import (
#     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
#     LoadingCondition, AnalysisControl, Environment, CathodicProtection,
#     BS7910Version, InitialCrack, CrackLocation, WeldType, Zone,
#     JointDefinition, ResultWithHistory, ResultHistory
# )

# from app.screens.fatigue.shared.ui_rules import (
#     compute_ui_state, UIFieldsState
# )

# logger = logging.getLogger(__name__)


# class FatigueSingleHandlers:
#     """
#     Centralized event handlers for single fatigue analysis screen.
    
#     Features:
#     - Auto-save with debouncing
#     - Result persistence
#     - Chart updates
#     - UI state management for field enabling/disabling
#     """
    
#     AUTOSAVE_DELAY_MS = 800  # Debounce delay for auto-save
    
#     def __init__(self, ctx: 'AppContext', state: 'FatigueSingleState'):
#         self.ctx = ctx
#         self.state = state
#         self._autosave_timer: Optional[ui.timer] = None
#         self._save_indicator_timer: Optional[ui.timer] = None
        
#         # UI state management
#         self.ui_fields_state: Optional[UIFieldsState] = None
#         self._ui_updating: bool = False  # Guard flag to prevent events during UI updates
    
#     # =======================================================================
#     # VALUE EXTRACTION HELPER
#     # =======================================================================
    
#     def _extract_value(self, value, as_type=float):
#         """
#         Extract value from NiceGUI event args.
        
#         Handles both direct values and e.args format (list/tuple).
#         """
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if value is None:
#             return None
        
#         if as_type == float:
#             return float(value)
#         elif as_type == int:
#             return int(value)
#         elif as_type == bool:
#             return bool(value)
#         elif as_type == str:
#             return str(value)
#         return value
    
#     # =======================================================================
#     # AUTO-SAVE MECHANISM
#     # =======================================================================
    
#     def _schedule_autosave(self):
#         """Schedule an auto-save with debouncing."""
#         # Don't schedule if nothing is dirty
#         if not self.state.is_dirty:
#             return
        
#         # Cancel existing timer
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
        
#         # Show "saving..." indicator
#         self.state.save_status = 'saving'
#         self._refresh_toolbar()
        
#         # Schedule new save
#         self._autosave_timer = ui.timer(
#             self.AUTOSAVE_DELAY_MS / 1000,
#             self._perform_autosave,
#             once=True
#         )

#     def _perform_autosave(self):
#         """Actually save to database."""
#         if not self.state.is_dirty:
#             self.state.save_status = 'idle'
#             return
        
#         if not self.state.session_id:
#             logger.warning("Auto-save skipped: no session_id")
#             self.state.save_status = 'idle'
#             return
        
#         try:
#             dirty = self.state.dirty_fields
#             logger.debug(f"Auto-save: dirty fields = {dirty}")
            
#             if 'config' in dirty:
#                 self.ctx.fatigue_engine.service.update_session_config(
#                     self.state.session_id,
#                     self.state.config
#                 )
#                 logger.debug(f"Auto-saved config for session {self.state.session_id}")
            
#             if 'joint' in dirty and self.state.joint_db_id:
#                 self.ctx.fatigue_engine.service.update_joint(
#                     self.state.joint_db_id,
#                     self.state.joint
#                 )
#                 logger.debug(f"Auto-saved joint {self.state.joint_db_id}")
            
#             # Success
#             self.state.clear_dirty()
#             self.state.save_status = 'saved'
#             self.state.save_error = None
#             self.state.last_saved_at = datetime.now().strftime('%H:%M:%S')
            
#             # Reset to idle after 2 seconds
#             ui.timer(2.0, lambda: self._reset_save_status(), once=True)
            
#         except Exception as e:
#             logger.error(f"Auto-save failed: {e}", exc_info=True)
#             self.state.save_status = 'error'
#             self.state.save_error = str(e)
#             ui.notify(f"! Save failed: {e}", type='warning', timeout=5000)
        
#         finally:
#             self._refresh_toolbar()

#     def _reset_save_status(self):
#         """Reset save status to idle after showing 'saved'."""
#         if self.state.save_status == 'saved':
#             self.state.save_status = 'idle'
#             self._refresh_toolbar()

#     def retry_save(self):
#         """Manually retry failed save."""
#         if self.state.save_status == 'error':
#             self.state.save_status = 'saving'
#             self._refresh_toolbar()
#             self._perform_autosave()
    
#     def _show_save_indicator(self):
#         """Show brief 'Saved' indicator."""
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'show_saved'):
#             toolbar.show_saved()
    
#     def _flush_autosave(self):
#         """Force immediate save (call before calculation)."""
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
#             self._autosave_timer = None
        
#         if self.state.is_dirty:
#             self._perform_autosave()
    
#     # =======================================================================
#     # GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_geometry_change(self, field: str, value):
#         """Handle geometry input change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
    
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         geom = self.state.config.geometry
#         if field == 'outer_diameter_mm':
#             self.state.config.geometry = PipeGeometry(value, geom.wall_thickness_mm)
#         elif field == 'wall_thickness_mm':
#             self.state.config.geometry = PipeGeometry(geom.outer_diameter_mm, value)
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_geometry_panel()
#         self._refresh_crack_panel()  # a/B ratio depends on wall thickness
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # MATERIAL HANDLERS
#     # =======================================================================
    
#     def on_material_change(self, weld_type: str, field: str, value):
#         """Handle material property change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         if weld_type == 'pipe_pipe':
#             mat = self.state.config.material_pipe_pipe
#         else:
#             mat = self.state.config.material_pipe_flange
        
#         # Create new MaterialProperties with updated field
#         new_mat = MaterialProperties(
#             yield_strength_mpa=value if field == 'yield_strength_mpa' else mat.yield_strength_mpa,
#             ultimate_strength_mpa=value if field == 'ultimate_strength_mpa' else mat.ultimate_strength_mpa,
#             elastic_modulus_mpa=value if field == 'elastic_modulus_mpa' else mat.elastic_modulus_mpa,
#             poisson_ratio=value if field == 'poisson_ratio' else mat.poisson_ratio,
#             ctod_mm=value if field == 'ctod_mm' else mat.ctod_mm,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.material_pipe_pipe = new_mat
#         else:
#             self.state.config.material_pipe_flange = new_mat
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_material_panel()
#         self._refresh_crack_panel()  # Active props display shows Kmat
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # SCF HANDLERS
#     # =======================================================================
    
#     def on_scf_change(self, weld_type: str, field: str, value):
#         """Handle SCF change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         if weld_type == 'pipe_pipe':
#             scf = self.state.config.scf_pipe_pipe
#         else:
#             scf = self.state.config.scf_pipe_flange
        
#         new_scf = SCFValues(
#             ktm=value if field == 'ktm' else scf.ktm,
#             ktb=value if field == 'ktb' else scf.ktb,
#             ksr=value if field == 'ksr' else scf.ksr,
#         )
        
#         if weld_type == 'pipe_pipe':
#             self.state.config.scf_pipe_pipe = new_scf
#         else:
#             self.state.config.scf_pipe_flange = new_scf
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_crack_panel()  # Active props display shows SCF
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # ENVIRONMENT HANDLERS
#     # =======================================================================
    
#     def on_environment_change(self, field: str, value):
#         """Handle environment setting change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         if field == 'environment':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.config.environment = Environment.from_string(value)
        
#         elif field == 'in_weld':
#             value = self._extract_value(value, bool)
#             if value is not None:
#                 self.state.config.in_weld = value
        
#         elif field == 'cathodic_protection':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.config.cathodic_protection = CathodicProtection.from_string(value)
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
        
#         # Update UI state when environment changes (affects cathodic visibility)
#         if field == 'environment':
#             self._update_ui_for_selections()
    
#     # =======================================================================
#     # LOADING CONDITION HANDLERS
#     # =======================================================================
    
#     def on_loading_change(self, field: str, value):
#         """Handle loading condition change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         load = self.state.config.default_loading
        
#         # Create new LoadingCondition with updated field
#         self.state.config.default_loading = LoadingCondition(
#             membrane_stress_mpa=load.membrane_stress_mpa,
#             bending_stress_mpa=load.bending_stress_mpa,
#             ref_membrane_ratio_pp=value if field == 'ref_membrane_ratio_pp' else load.ref_membrane_ratio_pp,
#             ref_membrane_ratio_pf=value if field == 'ref_membrane_ratio_pf' else load.ref_membrane_ratio_pf,
#             ref_bending_ratio=value if field == 'ref_bending_ratio' else load.ref_bending_ratio,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_crack_panel()  # Active props display shows Pm0
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # WELD GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_weld_geometry_change(self, field: str, value):
#         """Handle weld geometry change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         wg = self.state.config.weld_geometry
#         self.state.config.weld_geometry = WeldGeometry(
#             attachment_length_mm=value if field == 'attachment_length_mm' else wg.attachment_length_mm,
#             hi_low_mm=value if field == 'hi_low_mm' else wg.hi_low_mm,
#             wt_tolerance_percent=value if field == 'wt_tolerance_percent' else wg.wt_tolerance_percent,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # CRACK HANDLERS
#     # =======================================================================
    
#     def on_crack_change(self, field: str, value):
#         """Handle crack parameter change."""
#         if self._ui_updating:
#             return
        
#         if self.state.joint is None:
#             # Create default joint if none exists
#             self.state.joint = JointDefinition(
#                 joint_id='J001',
#                 weld_type=WeldType.PIPE_PIPE,
#                 crack_location=CrackLocation.EXTERNAL,
#                 zone=Zone.A,
#                 initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#             )
        
#         crack = self.state.joint.initial_crack
        
#         # Handle dimension fields
#         if field in ('depth_mm', 'half_length_mm', 'length_mm', 'two_c_mm', 'embedment_mm'):
#             value = self._extract_value(value, float)
#             if value is None:
#                 return
            
#             if field == 'depth_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=value,
#                     half_length_mm=crack.half_length_mm,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field == 'half_length_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=value,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field in ('length_mm', 'two_c_mm'):  # Full 2c
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=value / 2,
#                     embedment_mm=crack.embedment_mm
#                 )
#             elif field == 'embedment_mm':
#                 self.state.joint.initial_crack = InitialCrack(
#                     depth_mm=crack.depth_mm,
#                     half_length_mm=crack.half_length_mm,
#                     embedment_mm=value
#                 )
        
#         # Handle enum fields
#         elif field == 'crack_location':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.crack_location = CrackLocation.from_string(value)
        
#         elif field == 'weld_type':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.weld_type = WeldType.from_string(value)
        
#         elif field == 'zone':
#             value = self._extract_value(value, str)
#             if value:
#                 self.state.joint.zone = Zone.from_string(value)
        
#         self.state.mark_dirty('joint')
#         self._schedule_autosave()
#         self._refresh_crack_panel()
#         self._refresh_toolbar()

#         # Update UI state when weld_type or crack_location changes
#         if field in ('weld_type', 'crack_location'):
#             self._update_ui_for_selections()
    
#     # =======================================================================
#     # CONTROL HANDLERS
#     # =======================================================================
    
#     def on_control_change(self, field: str, value):
#         """Handle analysis control change."""
#         if self.state.config is None:
#             return
#         if self._ui_updating:
#             return
        
#         ctrl = self.state.config.analysis_control
        
#         # Extract value based on expected type
#         if field in ('n_blocks', 'n_increments', 'max_years', 'history_interval'):
#             value = self._extract_value(value, int)
#         elif field == 'bs7910_version':
#             value = self._extract_value(value, int)
#         elif field == 'store_history':
#             value = self._extract_value(value, bool)
#         else:
#             value = self._extract_value(value, float)
        
#         if value is None:
#             return
        
#         self.state.config.analysis_control = AnalysisControl(
#             n_blocks=value if field == 'n_blocks' else ctrl.n_blocks,
#             n_increments=value if field == 'n_increments' else ctrl.n_increments,
#             max_years=value if field == 'max_years' else ctrl.max_years,
#             bs7910_version=BS7910Version(value) if field == 'bs7910_version' else ctrl.bs7910_version,
#             store_history=value if field == 'store_history' else ctrl.store_history,
#             history_interval=value if field == 'history_interval' else ctrl.history_interval,
#         )
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # HISTOGRAM HANDLERS
#     # =======================================================================
    
#     def on_histogram_path_change(self, path: str):
#         """Handle histogram path change."""
#         if self._ui_updating:
#             return
        
#         old_path = self.state.histogram_path
#         self.state.histogram_path = path
        
#         if self.state.config:
#             self.state.config.histogram_dataset_id = path
        
#         if old_path and old_path != path:
#             logger.info(f"Histogram path changed from {old_path} to {path}")
        
#         self.state.mark_dirty('config')
#         self._schedule_autosave()
#         self._update_depth_options()
#         self._refresh_toolbar()
    
#     def on_histogram_validation(self, is_valid: bool, message: str):
#         """Handle histogram validation result."""
#         self.state.histogram_valid = is_valid
#         self.state.histogram_error = None if is_valid else message
    
#     def on_depth_change(self, depth_ft):
#         """Handle water depth change."""
#         if self._ui_updating:
#             return
        
#         depth_ft = self._extract_value(depth_ft, int)
#         if depth_ft is None:
#             return
        
#         if self.state.config:
#             self.state.config.water_depth_ft = float(depth_ft)
#             self.state.mark_dirty('config')
#             self._schedule_autosave()
#             self._refresh_toolbar()
    
#     def _update_depth_options(self):
#         """Update depth selector with available depths."""
#         depth_select = self.state.components.get('depth_select')
#         if not depth_select:
#             return
        
#         if self.state.histogram_path:
#             try:
#                 available = self.ctx.fatigue_engine._histogram_loader.get_available_depths(
#                     Path(self.state.histogram_path)
#                 )
#                 if available:
#                     depth_select.options = available
#                     current = int(self.state.config.water_depth_ft) if self.state.config else 5000
#                     if current not in available:
#                         depth_select.value = available[0]
#                         self.on_depth_change(available[0])
#             except Exception as e:
#                 logger.warning(f"Failed to get depths: {e}")
    
#     # =======================================================================
#     # CALCULATION
#     # =======================================================================
    
#     async def on_calculate(self):
#         """Run fatigue analysis."""
#         if not self.state.can_calculate:
#             ui.notify("Cannot calculate - check inputs", type='warning')
#             return
        
#         # Flush any pending saves
#         self._flush_autosave()
        
#         # Compute inputs hash BEFORE calculation
#         from app.services.fatigue.types import compute_inputs_hash
#         inputs_hash = compute_inputs_hash(self.state.config, self.state.joint)
        
#         # Start calculation
#         self.state.start_calculation()
#         self._refresh_toolbar()
        
#         try:
#             # Ensure histogram is snapshotted
#             if self.state.histogram and self.state.histogram_path:
#                 if not self.ctx.fatigue_engine.service.has_histogram_snapshot(self.state.session_id):
#                     self.state.update_progress(0.05, "Saving histogram snapshot...")
#                     self.ctx.fatigue_engine.service.snapshot_histogram(
#                         session_id=self.state.session_id,
#                         histogram=self.state.histogram,
#                         source_path=self.state.histogram_path,
#                         water_depth_ft=self.state.config.water_depth_ft
#                     )
#                     logger.info(f"Created histogram snapshot for session {self.state.session_id}")
            
#             # Ensure we have a joint
#             if self.state.joint is None:
#                 self.state.joint = JointDefinition(
#                     joint_id='J001',
#                     weld_type=WeldType.PIPE_PIPE,
#                     crack_location=CrackLocation.EXTERNAL,
#                     zone=Zone.A,
#                     initial_crack=InitialCrack(depth_mm=0.5, half_length_mm=1.0)
#                 )
            
#             # If no joint in DB, create one
#             if not self.state.joint_db_id:
#                 self.state.joint_db_id = self.ctx.fatigue_engine.service.add_joint(
#                     self.state.session_id,
#                     self.state.joint
#                 )
            
#             self.state.update_progress(0.1, "Running analysis...")
            
#             # Progress callback
#             def progress_cb(progress: float, message: str):
#                 self.state.update_progress(0.1 + progress * 0.8, message)
#                 self._refresh_toolbar()
            
#             # Run analysis
#             result = await run.io_bound(
#                 self.ctx.fatigue_engine.service.run_single_analysis,
#                 self.state.session_id,
#                 self.state.joint_db_id,
#                 progress_cb
#             )
            
#             # Store inputs hash
#             self.ctx.fatigue_engine.service.store_inputs_hash(
#                 self.state.joint_db_id, 
#                 inputs_hash
#             )
#             self.state.set_calc_hash(inputs_hash)
            
#             # Get result with history
#             result_with_history = self.ctx.fatigue_engine.service.get_result_with_history(
#                 self.state.joint_db_id
#             )
            
#             if result_with_history:
#                 self.state.set_result(result_with_history)
#                 self._update_charts_with_result(result_with_history)
#                 ui.notify(
#                     f"Analysis complete: {result_with_history.remaining_life_years:.1f} years",
#                     type='positive'
#                 )
#             else:
#                 self.state.set_result(self._convert_result(result))
#                 ui.notify("Analysis complete", type='positive')
            
#         except Exception as e:
#             logger.error(f"Calculation failed: {e}", exc_info=True)
#             self.state.set_error(str(e))
#             ui.notify(f"Calculation failed: {e}", type='negative')
        
#         finally:
#             self.state.finish_calculation()
#             self._refresh_toolbar()
#             self._refresh_summary()

#     def _convert_result(self, result) -> ResultWithHistory:
#         """Convert CrackGrowthResult to ResultWithHistory."""
#         history = ResultHistory()
#         if result.history and len(result.history) > 0:
#             history = ResultHistory.from_crack_growth_history(result.history)
        
#         return ResultWithHistory(
#             remaining_life_years=result.remaining_life_years,
#             failure_mode=result.failure_mode.value,
#             final_a_mm=result.final_a_mm,
#             final_2c_mm=result.final_2c_mm,
#             final_Lr=result.final_Lr,
#             final_Kr=result.final_Kr,
#             cycles_to_failure=result.cycles_to_failure,
#             histogram_loops=result.histogram_loops,
#             a_over_B=result.a_over_B,
#             a_over_2c=result.a_over_2c,
#             kmat_mpa_sqrt_m=result.kmat_mpa_sqrt_m,
#             history=history,
#             calculated_at=result.completed_at,
#             calculation_time_seconds=result.calculation_time_seconds,
#         )
    
#     # =======================================================================
#     # CHART UPDATES
#     # =======================================================================
    
#     def _update_charts_with_result(self, result: ResultWithHistory):
#         """Update all charts with result data."""
#         try:
#             history = result.history
            
#             # Crack growth chart
#             chart = self.state.components.get('crack_growth_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'a_mm': history.a_mm,
#                     'two_c_mm': history.two_c_mm,
#                 })
            
#             # FAD chart
#             chart = self.state.components.get('fad_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(None, result, {
#                     'Lr': history.Lr,
#                     'Kr': history.Kr,
#                 })
            
#             # Delta K chart
#             chart = self.state.components.get('delta_k_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(result, {
#                     'years': history.years,
#                     'delta_K': history.delta_K,
#                 })
            
#             # Histogram chart
#             if self.state.histogram:
#                 chart = self.state.components.get('histogram_chart')
#                 if chart and hasattr(chart, 'update'):
#                     chart.update(self.state.histogram)
            
#             # Summary card
#             self._refresh_summary()
            
#         except Exception as e:
#             logger.error(f"Error updating charts: {e}")
    
#     # =======================================================================
#     # UI REFRESH HELPERS
#     # =======================================================================
    
#     def _refresh_toolbar(self):
#         """Refresh toolbar state."""
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'refresh'):
#             toolbar.refresh()
    
#     def _refresh_summary(self):
#         """Refresh summary card."""
#         summary = self.state.components.get('summary_card')
#         if summary and hasattr(summary, 'refresh'):
#             summary.refresh()
    
#     def _refresh_geometry_panel(self):
#         """Refresh geometry panel calculated values."""
#         panel = self.state.components.get('geometry_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_material_panel(self):
#         """Refresh material panel calculated values."""
#         panel = self.state.components.get('material_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_crack_panel(self):
#         """Refresh crack panel (ratios and active props)."""
#         panel = self.state.components.get('crack_panel')
#         if panel:
#             if hasattr(panel, 'update_calculated'):
#                 panel.update_calculated()
#             if hasattr(panel, '_update_active_props_display'):
#                 panel._update_active_props_display()
    
#     # =======================================================================
#     # UI STATE MANAGEMENT
#     # =======================================================================
    
#     def _compute_ui_state(self):
#         """Compute UI field states based on current selections."""
#         if self.state.config is None or self.state.joint is None:
#             return
        
#         self.ui_fields_state = compute_ui_state(
#             weld_type=self.state.joint.weld_type,
#             crack_location=self.state.joint.crack_location,
#             environment=self.state.config.environment,
#             pp_yield=self.state.config.material_pipe_pipe.yield_strength_mpa,
#             pf_yield=self.state.config.material_pipe_flange.yield_strength_mpa,
#         )
    
#     def _apply_ui_state(self):
#         """Apply computed UI state to all components."""
#         if self.ui_fields_state is None:
#             return
        
#         fs = self.ui_fields_state
#         is_pipe_pipe = fs.material_pp_tab.enabled  # True if PP is active
        
#         # Material panel - set readonly on inactive fields
#         material_panel = self.state.components.get('material_panel')
#         if material_panel and hasattr(material_panel, 'set_active_weld_type'):
#             material_panel.set_active_weld_type(is_pipe_pipe)
        
#         # SCF panel - set readonly on inactive fields
#         scf_panel = self.state.components.get('scf_panel')
#         if scf_panel and hasattr(scf_panel, 'set_active_weld_type'):
#             scf_panel.set_active_weld_type(is_pipe_pipe)
        
#         # Crack panel - embedment visibility
#         crack_panel = self.state.components.get('crack_panel')
#         if crack_panel and hasattr(crack_panel, 'set_embedment_enabled'):
#             crack_panel.set_embedment_enabled(fs.embedment_p.enabled)
        
#         # Environment panel - cathodic visibility
#         env_panel = self.state.components.get('environment_panel')
#         if env_panel and hasattr(env_panel, 'set_cathodic_enabled'):
#             env_panel.set_cathodic_enabled(fs.cathodic_protection.enabled)
    
#     def _update_ui_for_selections(self):
#         """Compute and apply UI state with guard flag."""
#         self._ui_updating = True
#         try:
#             self._compute_ui_state()
#             self._apply_ui_state()
#         finally:
#             self._ui_updating = False
    
#     # =======================================================================
#     # EXPORT
#     # =======================================================================
    
#     async def on_export_results(self):
#         """Export results to file."""
#         if not self.state.has_result:
#             ui.notify("No results to export", type='warning')
#             return
        
#         try:
#             import tempfile
#             import json
            
#             result = self.state.result
#             export_data = {
#                 'session_id': self.state.session_id,
#                 'session_name': self.state.session_name,
#                 'joint': self.state.joint.to_dict() if self.state.joint else None,
#                 'result': result.to_dict() if result else None,
#                 'config': self.state.config.to_dict() if self.state.config else None,
#             }
            
#             with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
#                 json.dump(export_data, f, indent=2)
#                 ui.download(f.name, f'fatigue_result_{self.state.session_id[:8]}.json')
            
#             ui.notify("Results exported", type='positive')
            
#         except Exception as e:
#             logger.error(f"Export failed: {e}")
#             ui.notify(f"Export failed: {e}", type='negative')

#     # =======================================================================
#     # PANEL EXPANSION HANDLERS
#     # =======================================================================

#     def on_panel_expand(self, panel_name: str, expanded: bool):
#         """Handle panel expansion state change."""
#         # Handle e.args format
#         if isinstance(expanded, (list, tuple)):
#             expanded = expanded[0] if expanded else False
#         self.state.expanded_panels[panel_name] = bool(expanded)

























# # app/screens/fatigue/single/handlers.py
# """
# Event handlers for single fatigue analysis screen.

# Works with new 3-table architecture:
# - All inputs in FatigueSession
# - Calculation snapshots in FatigueAnalysis
# - Single update_session() for autosave
# """

# import logging
# from typing import Optional, TYPE_CHECKING, Any
# from pathlib import Path
# from datetime import datetime
# from nicegui import ui, run

# if TYPE_CHECKING:
#     from app.app_context import AppContext
#     from .state import FatigueSingleState

# logger = logging.getLogger(__name__)


# class FatigueSingleHandlers:
#     """
#     Centralized event handlers for single fatigue analysis screen.
    
#     Features:
#     - Auto-save with debouncing
#     - Calculation execution
#     - Chart updates
#     - UI state management
#     """
    
#     AUTOSAVE_DELAY_MS = 800
    
#     def __init__(self, ctx: 'AppContext', state: 'FatigueSingleState'):
#         self.ctx = ctx
#         self.state = state
#         self._autosave_timer: Optional[ui.timer] = None
#         self._pending_updates: dict = {}  # Accumulate changes for batch save
        
#         # UI state management
#         self._ui_updating: bool = False
    
#     # =======================================================================
#     # VALUE EXTRACTION
#     # =======================================================================
    
#     def _extract_value(self, value: Any, as_type=float) -> Any:
#         """Extract value from event args."""
#         if isinstance(value, (list, tuple)):
#             value = value[0] if value else None
        
#         if value is None:
#             return None
        
#         if as_type == float:
#             return float(value)
#         elif as_type == int:
#             return int(value)
#         elif as_type == bool:
#             return bool(value)
#         elif as_type == str:
#             return str(value)
#         return value
    
#     # =======================================================================
#     # AUTO-SAVE
#     # =======================================================================
    
#     def _schedule_autosave(self, **updates):
#         """Schedule autosave with debouncing."""
#         # Accumulate updates
#         self._pending_updates.update(updates)
        
#         if not self._pending_updates:
#             return
        
#         # Cancel existing timer
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
        
#         # Show saving indicator
#         self.state.save_status = 'saving'
#         self._refresh_toolbar()
        
#         # Schedule save
#         self._autosave_timer = ui.timer(
#             self.AUTOSAVE_DELAY_MS / 1000,
#             self._perform_autosave,
#             once=True
#         )
    
#     def _perform_autosave(self):
#         """Actually save to database."""
#         if not self._pending_updates:
#             self.state.save_status = 'idle'
#             return
        
#         if not self.state.session_id:
#             logger.warning("Auto-save skipped: no session_id")
#             self.state.save_status = 'idle'
#             return
        
#         try:
#             # Save all pending updates
#             self.ctx.fatigue_engine.service.update_session(
#                 self.state.session_id,
#                 **self._pending_updates
#             )
            
#             logger.debug(f"Auto-saved: {list(self._pending_updates.keys())}")
            
#             # Clear pending
#             self._pending_updates.clear()
#             self.state.clear_dirty()
            
#             # Success
#             self.state.save_status = 'saved'
#             self.state.save_error = None
#             self.state.last_saved_at = datetime.now().strftime('%H:%M:%S')
            
#             # Reset to idle after delay
#             ui.timer(2.0, self._reset_save_status, once=True)
            
#         except Exception as e:
#             logger.error(f"Auto-save failed: {e}", exc_info=True)
#             self.state.save_status = 'error'
#             self.state.save_error = str(e)
#             ui.notify(f"! Save failed: {e}", type='warning', timeout=5000)
        
#         finally:
#             self._refresh_toolbar()
    
#     def _reset_save_status(self):
#         if self.state.save_status == 'saved':
#             self.state.save_status = 'idle'
#             self._refresh_toolbar()
    
#     def _flush_autosave(self):
#         """Force immediate save."""
#         if self._autosave_timer:
#             self._autosave_timer.cancel()
#             self._autosave_timer = None
        
#         if self._pending_updates:
#             self._perform_autosave()
    
#     # =======================================================================
#     # GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_geometry_change(self, field: str, value):
#         """Handle geometry input change."""
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         # Update local state
#         self.state.update_field(field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{field: value})
        
#         # Refresh UI
#         self._refresh_geometry_panel()
#         self._refresh_crack_panel()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # MATERIAL HANDLERS
#     # =======================================================================
    
#     def on_material_change(self, weld_type: str, field: str, value):
#         """Handle material property change."""
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         # Map field to session column
#         prefix = 'pp_' if weld_type == 'pipe_pipe' else 'pf_'
        
#         field_map = {
#             'yield_strength_mpa': f'{prefix}yield_mpa',
#             'ultimate_strength_mpa': f'{prefix}ultimate_mpa',
#             'elastic_modulus_mpa': f'{prefix}elastic_modulus_mpa',
#             'poisson_ratio': f'{prefix}poisson_ratio',
#             'ctod_mm': f'{prefix}ctod_mm',
#         }
        
#         db_field = field_map.get(field, f'{prefix}{field}')
        
#         # Update local state
#         self.state.update_field(db_field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{db_field: value})
        
#         # Refresh UI
#         self._refresh_material_panel()
#         self._refresh_crack_panel()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # SCF HANDLERS
#     # =======================================================================
    
#     def on_scf_change(self, weld_type: str, field: str, value):
#         """Handle SCF change."""
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         # Map to session column
#         prefix = 'scf_pp_' if weld_type == 'pipe_pipe' else 'scf_pf_'
#         db_field = f'{prefix}{field}'
        
#         # Update local state
#         self.state.update_field(db_field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{db_field: value})
        
#         # Refresh UI
#         self._refresh_crack_panel()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # ENVIRONMENT HANDLERS
#     # =======================================================================
    
#     def on_environment_change(self, field: str, value):
#         """Handle environment setting change."""
#         if self._ui_updating:
#             return
        
#         if field == 'environment':
#             value = self._extract_value(value, str)
#         elif field == 'in_weld':
#             value = self._extract_value(value, bool)
#             value = 1 if value else 0  # Store as int
#         elif field == 'cathodic_protection':
#             value = self._extract_value(value, str)
        
#         if value is None:
#             return
        
#         # Update local state
#         self.state.update_field(field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{field: value})
        
#         # Update UI
#         self._refresh_toolbar()
        
#         # Update cathodic visibility if environment changed
#         if field == 'environment':
#             self._update_ui_for_selections()
    
#     # =======================================================================
#     # LOADING HANDLERS
#     # =======================================================================
    
#     def on_loading_change(self, field: str, value):
#         """Handle loading parameter change."""
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         # Update local state
#         self.state.update_field(field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{field: value})
        
#         # Refresh UI
#         self._refresh_crack_panel()
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # WELD GEOMETRY HANDLERS
#     # =======================================================================
    
#     def on_weld_geometry_change(self, field: str, value):
#         """Handle weld geometry change."""
#         if self._ui_updating:
#             return
        
#         value = self._extract_value(value, float)
#         if value is None:
#             return
        
#         # Map field to session column
#         field_map = {
#             'attachment_length_mm': 'weld_attachment_length_mm',
#             'hi_low_mm': 'weld_hi_low_mm',
#             'wt_tolerance_percent': 'weld_wt_tolerance_percent',
#         }
#         db_field = field_map.get(field, field)
        
#         # Update local state
#         self.state.update_field(db_field, value)
        
#         # Schedule save
#         self._schedule_autosave(**{db_field: value})
        
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # CRACK/JOINT HANDLERS
#     # =======================================================================
    
#     def on_crack_change(self, field: str, value):
#         """Handle crack/joint parameter change."""
#         if self._ui_updating:
#             return
        
#         updates = {}
        
#         if field in ('depth_mm', 'initial_a_mm'):
#             value = self._extract_value(value, float)
#             if value is not None:
#                 updates['initial_a_mm'] = value
#                 self.state.update_field('initial_a_mm', value)
        
#         elif field in ('half_length_mm', 'length_mm', 'two_c_mm', 'initial_2c_mm'):
#             value = self._extract_value(value, float)
#             if value is not None:
#                 # Convert half_length to 2c if needed
#                 if field == 'half_length_mm':
#                     value = value * 2
#                 updates['initial_2c_mm'] = value
#                 self.state.update_field('initial_2c_mm', value)
        
#         elif field == 'embedment_mm':
#             value = self._extract_value(value, float)
#             if value is not None:
#                 updates['embedment_p_mm'] = value
#                 self.state.update_field('embedment_p_mm', value)
        
#         elif field == 'crack_location':
#             value = self._extract_value(value, str)
#             # Handle integer index from select
#             if isinstance(value, int):
#                 index_map = {0: 'EXT', 1: 'INT', 2: 'EMB', 3: 'PLT', 4: 'EPL'}
#                 value = index_map.get(value)
#             if value:
#                 updates['crack_location'] = value
#                 self.state.update_field('crack_location', value)
        
#         elif field == 'weld_type':
#             value = self._extract_value(value, str)
#             # Handle integer index from select
#             if isinstance(value, int):
#                 index_map = {0: 'B', 1: 'A', 2: 'C'}
#                 value = index_map.get(value)
#             if value:
#                 updates['weld_type'] = value
#                 self.state.update_field('weld_type', value)
        
#         elif field == 'zone':
#             value = self._extract_value(value, str)
#             if value:
#                 updates['zone'] = value
#                 self.state.update_field('zone', value)
        
#         if updates:
#             self._schedule_autosave(**updates)
#             self._refresh_crack_panel()
#             self._refresh_toolbar()
            
#             # Update UI state if weld_type or crack_location changed
#             if 'weld_type' in updates or 'crack_location' in updates:
#                 self._update_ui_for_selections()
    
#     # =======================================================================
#     # CONTROL HANDLERS
#     # =======================================================================
    
#     def on_control_change(self, field: str, value):
#         """Handle analysis control change."""
#         if self._ui_updating:
#             return
        
#         if field in ('n_blocks', 'n_increments', 'max_years', 'bs7910_version'):
#             value = self._extract_value(value, int)
#         else:
#             value = self._extract_value(value, float)
        
#         if value is None:
#             return
        
#         self.state.update_field(field, value)
#         self._schedule_autosave(**{field: value})
#         self._refresh_toolbar()
    
#     # =======================================================================
#     # HISTOGRAM HANDLERS
#     # =======================================================================
    
#     def on_histogram_path_change(self, path: str):
#         """Handle histogram path change."""
#         if self._ui_updating:
#             return
        
#         self.state.histogram_path = path
#         self.state.update_field('histogram_dataset_id', path)
        
#         self._schedule_autosave(histogram_dataset_id=path)
#         self._update_depth_options()
#         self._refresh_toolbar()
    
#     def on_histogram_validation(self, is_valid: bool, message: str):
#         """Handle histogram validation result."""
#         self.state.histogram_valid = is_valid
#         self.state.histogram_error = None if is_valid else message
    
#     def on_depth_change(self, depth_ft):
#         """Handle water depth change."""
#         if self._ui_updating:
#             return
        
#         depth_ft = self._extract_value(depth_ft, float)
#         if depth_ft is None:
#             return
        
#         self.state.update_field('water_depth_ft', depth_ft)
#         self._schedule_autosave(water_depth_ft=depth_ft)
#         self._refresh_toolbar()
    
#     def _update_depth_options(self):
#         """Update depth selector options."""
#         depth_select = self.state.components.get('depth_select')
#         if not depth_select or not self.state.histogram_path:
#             return
        
#         try:
#             available = self.ctx.fatigue_engine._histogram_loader.get_available_depths(
#                 Path(self.state.histogram_path)
#             )
#             if available:
#                 depth_select.options = available
#                 current = self.state.session.water_depth_ft if self.state.session else 5000
#                 if current not in available:
#                     depth_select.value = available[0]
#                     self.on_depth_change(available[0])
#         except Exception as e:
#             logger.warning(f"Failed to get depths: {e}")
    
#     # =======================================================================
#     # CALCULATION
#     # =======================================================================
    
#     async def on_calculate(self):
#         """Run fatigue analysis."""
#         if not self.state.can_calculate:
#             ui.notify("Cannot calculate - check inputs", type='warning')
#             return
        
#         # Flush pending saves
#         self._flush_autosave()
        
#         # Start calculation
#         self.state.start_calculation()
#         self._refresh_toolbar()
        
#         try:
#             # Ensure histogram snapshot
#             if self.state.histogram and self.state.histogram_path:
#                 if not self.ctx.fatigue_engine.service.has_histogram_snapshot(self.state.session_id):
#                     self.state.update_progress(0.05, "Saving histogram...")
#                     self.ctx.fatigue_engine.service.snapshot_histogram(
#                         session_id=self.state.session_id,
#                         histogram=self.state.histogram,
#                         source_path=self.state.histogram_path,
#                         water_depth_ft=self.state.session.water_depth_ft
#                     )
            
#             self.state.update_progress(0.1, "Running analysis...")
            
#             def progress_cb(progress: float, message: str):
#                 self.state.update_progress(0.1 + progress * 0.8, message)
#                 self._refresh_toolbar()
            
#             # Run analysis
#             analysis = await run.io_bound(
#                 self.ctx.fatigue_engine.service.run_analysis,
#                 self.state.session_id,
#                 progress_cb
#             )
            
#             # Update state
#             self.state.set_analysis(analysis)
            
#             # Update charts
#             self._update_charts()
            
#             ui.notify(
#                 f"Analysis complete: {analysis.remaining_life_years:.1f} years",
#                 type='positive'
#             )
            
#         except Exception as e:
#             logger.error(f"Calculation failed: {e}", exc_info=True)
#             self.state.set_error(str(e))
#             ui.notify(f"Calculation failed: {e}", type='negative')
        
#         finally:
#             self.state.finish_calculation()
#             self._refresh_toolbar()
#             self._refresh_summary()
    
#     # =======================================================================
#     # CHART UPDATES
#     # =======================================================================
    
#     def _update_charts(self):
#         """Update all charts with current analysis."""
#         if not self.state.analysis:
#             return
        
#         analysis = self.state.analysis
#         history = analysis.get_history()
        
#         try:
#             # Crack growth chart
#             chart = self.state.components.get('crack_growth_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(analysis, history)
            
#             # FAD chart
#             chart = self.state.components.get('fad_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(None, analysis, history)
            
#             # Delta K chart
#             chart = self.state.components.get('delta_k_chart')
#             if chart and hasattr(chart, 'update'):
#                 chart.update(analysis, history)
            
#             # Histogram chart
#             if self.state.histogram:
#                 chart = self.state.components.get('histogram_chart')
#                 if chart and hasattr(chart, 'update'):
#                     chart.update(self.state.histogram)
            
#         except Exception as e:
#             logger.error(f"Error updating charts: {e}")
    
#     # =======================================================================
#     # UI REFRESH
#     # =======================================================================
    
#     def _refresh_toolbar(self):
#         toolbar = self.state.components.get('toolbar')
#         if toolbar and hasattr(toolbar, 'refresh'):
#             toolbar.refresh()
    
#     def _refresh_summary(self):
#         summary = self.state.components.get('summary_card')
#         if summary and hasattr(summary, 'refresh'):
#             summary.refresh()
    
#     def _refresh_geometry_panel(self):
#         panel = self.state.components.get('geometry_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_material_panel(self):
#         panel = self.state.components.get('material_panel')
#         if panel and hasattr(panel, 'update_calculated'):
#             panel.update_calculated()
    
#     def _refresh_crack_panel(self):
#         panel = self.state.components.get('crack_panel')
#         if panel:
#             if hasattr(panel, 'update_calculated'):
#                 panel.update_calculated()
#             if hasattr(panel, '_update_active_props_display'):
#                 panel._update_active_props_display()
    
#     # =======================================================================
#     # UI STATE MANAGEMENT
#     # =======================================================================
    
#     def _update_ui_for_selections(self):
#         """Update UI field states based on current selections."""
#         self._ui_updating = True
#         try:
#             if not self.state.session:
#                 return
            
#             session = self.state.session
#             is_pipe_pipe = session.weld_type == 'B'
#             is_embedded = session.crack_location in ('EMB', 'EPL')
#             is_marine = session.environment == 'MARINE'
            
#             # Material panel
#             mat_panel = self.state.components.get('material_panel')
#             if mat_panel and hasattr(mat_panel, 'set_active_weld_type'):
#                 mat_panel.set_active_weld_type(is_pipe_pipe)
            
#             # SCF panel
#             scf_panel = self.state.components.get('scf_panel')
#             if scf_panel and hasattr(scf_panel, 'set_active_weld_type'):
#                 scf_panel.set_active_weld_type(is_pipe_pipe)
            
#             # Crack panel - embedment
#             crack_panel = self.state.components.get('crack_panel')
#             if crack_panel and hasattr(crack_panel, 'set_embedment_enabled'):
#                 crack_panel.set_embedment_enabled(is_embedded)
            
#             # Environment panel - cathodic
#             env_panel = self.state.components.get('environment_panel')
#             if env_panel and hasattr(env_panel, 'set_cathodic_enabled'):
#                 env_panel.set_cathodic_enabled(is_marine)
            
#         finally:
#             self._ui_updating = False
    
#     # =======================================================================
#     # PANEL EXPANSION
#     # =======================================================================
    
#     def on_panel_expand(self, panel_name: str, expanded: bool):
#         """Handle panel expansion."""
#         if isinstance(expanded, (list, tuple)):
#             expanded = expanded[0] if expanded else False
#         self.state.expanded_panels[panel_name] = bool(expanded)









# app/screens/fatigue/single/handlers.py
"""
Event handlers for single fatigue analysis screen.

Works with new 3-table architecture:
- All inputs in FatigueSession
- Calculation snapshots in FatigueAnalysis
- Single update_session() for autosave
"""

from dataclasses import field
import logging
from typing import Optional, TYPE_CHECKING, Any
from pathlib import Path
from datetime import datetime
from nicegui import ui, run
from app.services.fatigue.fad_constants import DESIGN_YIELD_MPA, PB0_DEFAULT, KM_DEFAULT

if TYPE_CHECKING:
    from app.app_context import AppContext
    from .state import FatigueSingleState

logger = logging.getLogger(__name__)


class FatigueSingleHandlers:
    """
    Centralized event handlers for single fatigue analysis screen.
    
    Features:
    - Auto-save with debouncing
    - Calculation execution
    - Chart updates
    - UI state management
    """
    
    AUTOSAVE_DELAY_MS = 800
    
    def __init__(self, ctx: 'AppContext', state: 'FatigueSingleState'):
        self.ctx = ctx
        self.state = state
        self._autosave_timer: Optional[ui.timer] = None
        self._pending_updates: dict = {}  # Accumulate changes for batch save
        
        # UI state management
        self._ui_updating: bool = False
    
    # =======================================================================
    # VALUE EXTRACTION
    # =======================================================================
    
    def _extract_value(self, value: Any, as_type=float) -> Any:
        """Extract value from event args."""
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        if value is None:
            return None
        
        if as_type == float:
            return float(value)
        elif as_type == int:
            return int(value)
        elif as_type == bool:
            return bool(value)
        elif as_type == str:
            return str(value)
        return value
    
    # =======================================================================
    # AUTO-SAVE
    # =======================================================================
    
    def _schedule_autosave(self, **updates):
        """Schedule autosave with debouncing."""
        # Accumulate updates
        self._pending_updates.update(updates)
        
        if not self._pending_updates:
            return
        
        # Cancel existing timer
        if self._autosave_timer:
            self._autosave_timer.cancel()
        
        # Show saving indicator
        self.state.save_status = 'saving'
        self._refresh_toolbar()
        
        # Schedule save
        self._autosave_timer = ui.timer(
            self.AUTOSAVE_DELAY_MS / 1000,
            self._perform_autosave,
            once=True
        )
    
    def _perform_autosave(self):
        print(f"DEBUG _perform_autosave called: {self._pending_updates}")
        """Actually save to database."""
        if not self._pending_updates:
            self.state.save_status = 'idle'
            return
        
        if not self.state.session_id:
            print("DEBUG: no session_id!")
            logger.warning("Auto-save skipped: no session_id")
            self.state.save_status = 'idle'
            return
        
        print(f"DEBUG: saving to session_id={self.state.session_id}")

        try:
            # Save all pending updates
            self.ctx.fatigue_service.update_session(
                self.state.session_id,
                **self._pending_updates
            )
            print("DEBUG: update_session SUCCESS")
            logger.debug(f"Auto-saved: {list(self._pending_updates.keys())}")
            
            # Clear pending
            self._pending_updates.clear()
            self.state.clear_dirty()
            
            # Success
            self.state.save_status = 'saved'
            self.state.save_error = None
            self.state.last_saved_at = datetime.now().strftime('%H:%M:%S')
            
            # Reset to idle after delay
            ui.timer(2.0, self._reset_save_status, once=True)
            
        except Exception as e:
            print(f"DEBUG: update_session FAILED: {e}")
            logger.error(f"Auto-save failed: {e}", exc_info=True)
            self.state.save_status = 'error'
            self.state.save_error = str(e)
            ui.notify(f"! Save failed: {e}", type='warning', timeout=5000)
        
        finally:
            self._refresh_toolbar()
    
    def _reset_save_status(self):
        if self.state.save_status == 'saved':
            self.state.save_status = 'idle'
            self._refresh_toolbar()
    
    def _flush_autosave(self):
        """Force immediate save."""
        if self._autosave_timer:
            self._autosave_timer.cancel()
            self._autosave_timer = None
        
        if self._pending_updates:
            self._perform_autosave()
    
    # =======================================================================
    # GEOMETRY HANDLERS
    # =======================================================================
    
    def on_geometry_change(self, field: str, value):
        """Handle geometry input change."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Update local state
        self.state.update_field(field, value)
        
        # Schedule save
        self._schedule_autosave(**{field: value})
        
        # Refresh UI
        self._refresh_geometry_panel()
        self._refresh_crack_panel()
        self._refresh_toolbar()
        self._update_geometry_viz()
    
    # =======================================================================
    # MATERIAL HANDLERS
    # =======================================================================
    
    def on_material_change(self, weld_type: str, field: str, value):
        """Handle material property change."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Map field to session column
        prefix = 'pp_' if weld_type == 'pipe_pipe' else 'pf_'
        
        field_map = {
            'yield_strength_mpa': f'{prefix}yield_mpa',
            'ultimate_strength_mpa': f'{prefix}ultimate_mpa',
            'elastic_modulus_mpa': f'{prefix}elastic_modulus_mpa',
            'poisson_ratio': f'{prefix}poisson_ratio',
            'ctod_mm': f'{prefix}ctod_mm',
        }
        
        db_field = field_map.get(field, f'{prefix}{field}')
        
        # Update local state
        self.state.update_field(db_field, value)
        
        # Schedule save
        self._schedule_autosave(**{db_field: value})
        
        # Refresh UI
        self._refresh_material_panel()
        self._refresh_crack_panel()
        self._refresh_toolbar()
    
    # =======================================================================
    # SCF HANDLERS
    # =======================================================================
    
    def on_scf_change(self, weld_type: str, field: str, value):
        """Handle SCF change."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Map to session column
        prefix = 'scf_pp_' if weld_type == 'pipe_pipe' else 'scf_pf_'
        db_field = f'{prefix}{field}'
        
        # Update local state
        self.state.update_field(db_field, value)
        
        # Schedule save
        self._schedule_autosave(**{db_field: value})
        
        # Refresh UI
        self._refresh_crack_panel()
        self._refresh_toolbar()
    
    # =======================================================================
    # ENVIRONMENT HANDLERS
    # =======================================================================
    
    # def on_environment_change(self, field: str, value):
    #     """Handle environment setting change."""
    #     if self._ui_updating:
    #         return
        
    #     if field == 'environment':
    #         value = self._extract_value(value, str)
    #     elif field == 'in_weld':
    #         value = self._extract_value(value, bool)
    #         value = 1 if value else 0  # Store as int
    #     elif field == 'cathodic_protection':
    #         value = self._extract_value(value, str)
        
    #     if value is None:
    #         return
        
    #     # Update local state
    #     self.state.update_field(field, value)
        
    #     # Schedule save
    #     self._schedule_autosave(**{field: value})
        
    #     # Update UI
    #     self._refresh_toolbar()
        
    #     # Update cathodic visibility if environment changed
    #     if field == 'environment':
    #         self._update_ui_for_selections()
    
    # =======================================================================
    # LOADING HANDLERS
    # =======================================================================
    
    def on_loading_change(self, field: str, value):
        """Handle loading parameter change."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Update local state
        self.state.update_field(field, value)
        
        # Schedule save
        self._schedule_autosave(**{field: value})
        
        # Refresh UI
        self._refresh_crack_panel()
        self._refresh_toolbar()
    
    # =======================================================================
    # WELD GEOMETRY HANDLERS
    # =======================================================================
    
    def on_weld_geometry_change(self, field: str, value):
        """Handle weld geometry change."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Map field to session column
        field_map = {
            'attachment_length_mm': 'weld_attachment_length_mm',
            'hi_low_mm': 'weld_hi_low_mm',
            'wt_tolerance_percent': 'weld_wt_tolerance_percent',
        }
        db_field = field_map.get(field, field)
        
        # Update local state
        self.state.update_field(db_field, value)
        
        # Schedule save
        self._schedule_autosave(**{db_field: value})
        
        self._refresh_toolbar()
    
    # =======================================================================
    # CRACK/JOINT HANDLERS
    # =======================================================================
    
    def on_crack_change(self, field: str, value):
        """Handle crack/joint parameter change."""
        if self._ui_updating:
            return
        
        updates = {}
        
        if field in ('depth_mm', 'initial_a_mm'):
            value = self._extract_value(value, float)
            if value is not None:
                updates['initial_a_mm'] = value
                self.state.update_field('initial_a_mm', value)
        
        elif field in ('half_length_mm', 'length_mm', 'two_c_mm', 'initial_2c_mm'):
            value = self._extract_value(value, float)
            if value is not None:
                # Convert half_length to 2c if needed
                if field == 'half_length_mm':
                    value = value * 2
                updates['initial_2c_mm'] = value
                self.state.update_field('initial_2c_mm', value)
        
        elif field == 'embedment_mm':
            value = self._extract_value(value, float)
            if value is not None:
                updates['embedment_p_mm'] = value
                self.state.update_field('embedment_p_mm', value)
        
        elif field == 'crack_location':
            value = self._extract_value(value, str)
            # Handle integer index from select
            if isinstance(value, int):
                index_map = {0: 'EXT', 1: 'INT', 2: 'EMB', 3: 'PLT', 4: 'EPL'}
                value = index_map.get(value)
            if value:
                updates['crack_location'] = value
                self.state.update_field('crack_location', value)
        
        elif field == 'weld_type':
            value = self._extract_value(value, str)
            # Handle integer index from select
            if isinstance(value, int):
                index_map = {0: 'B', 1: 'A', 2: 'C'}
                value = index_map.get(value)
            if value:
                updates['weld_type'] = value
                self.state.update_field('weld_type', value)
        
        elif field == 'zone':
            value = self._extract_value(value, str)
            if value:
                updates['zone'] = value
                self.state.update_field('zone', value)
        
        if updates:
            self._schedule_autosave(**updates)
            self._refresh_crack_panel()
            self._refresh_toolbar()
            
            # Update UI state if weld_type or crack_location changed
            if 'weld_type' in updates or 'crack_location' in updates:
                self._update_ui_for_selections()

            self._update_geometry_viz()
    
    # =======================================================================
    # CONTROL HANDLERS
    # =======================================================================
    
    def on_control_change(self, field: str, value):
        """Handle analysis control change."""
        if self._ui_updating:
            return
        
        if field in ('n_blocks', 'n_increments', 'max_years', 'bs7910_version'):
            value = self._extract_value(value, int)
        else:
            value = self._extract_value(value, float)
        
        if value is None:
            return
        
        self.state.update_field(field, value)
        self._schedule_autosave(**{field: value})
        self._refresh_toolbar()
    
    # =======================================================================
    # HISTOGRAM HANDLERS
    # =======================================================================
    
    def on_histogram_path_change(self, path: str):
        """Handle histogram path change."""
        if self._ui_updating:
            return
        
        self.state.histogram_path = path
        self.state.update_field('histogram_dataset_id', path)
        
        self._schedule_autosave(histogram_dataset_id=path)
        self._update_depth_options()
        self._load_histogram()
        self._refresh_toolbar()
    
    def on_histogram_validation(self, is_valid: bool, message: str):
        """Handle histogram validation result."""
        self.state.histogram_valid = is_valid
        self.state.histogram_error = None if is_valid else message
    
    def on_depth_change(self, depth_ft):
        """Handle water depth change."""
        if self._ui_updating:
            return
        
        depth_ft = self._extract_value(depth_ft, float)
        if depth_ft is None:
            return
        
        self.state.update_field('water_depth_ft', depth_ft)
        self._schedule_autosave(water_depth_ft=depth_ft)
        self._load_histogram()
        self._refresh_toolbar()
    
    def _update_depth_options(self):
        """Update depth selector options."""
        depth_select = self.state.components.get('depth_select')
        if not depth_select or not self.state.histogram_path:
            return
        
        try:
            available = self.ctx.fatigue_service._histogram_loader.get_available_depths(
                Path(self.state.histogram_path)
            )
            if available:
                depth_select.options = available
                current = self.state.session.water_depth_ft if self.state.session else 5000
                if current not in available:
                    depth_select.value = available[0]
                    self.on_depth_change(available[0])
        except Exception as e:
            logger.warning(f"Failed to get depths: {e}")
    
    def _load_histogram(self):
        """Load histogram data from path and depth."""
        if not self.state.histogram_path or not self.state.session:
            self.state.histogram = None
            self.state.histogram_valid = False
            return
        
        try:
            from app.services.fatigue.types import Zone
            
            depth = int(self.state.session.water_depth_ft)
            zone = Zone(self.state.session.zone) if self.state.session.zone else Zone.A
            
            # Load histogram using the loader
            histogram = self.ctx.fatigue_service._histogram_loader.load_histogram(
                zone=zone,
                depth_ft=depth,
                dataset_path=Path(self.state.histogram_path),
            )
            
            self.state.histogram = histogram
            self.state.histogram_valid = True
            self.state.histogram_error = None
            
            logger.info(f"Loaded histogram: {histogram.num_bins} bins, {histogram.total_cycles:.2e} cycles/year")
            
            # Update via ChartManager
            chart_manager = self.state.components.get('chart_manager')
            if chart_manager:
                chart_manager.update_histogram(histogram)
            
        except Exception as e:
            logger.error(f"Failed to load histogram: {e}", exc_info=True)
            self.state.histogram = None
            self.state.histogram_valid = False
            self.state.histogram_error = str(e)
        finally:
            self._refresh_toolbar()
    # =======================================================================
    # CALCULATION
    # =======================================================================
    
    # async def on_calculate(self):
    #     """Run fatigue analysis."""
    #     if not self.state.can_calculate:
    #         ui.notify("Cannot calculate - check inputs", type='warning')
    #         return
        
    #     # Flush pending saves
    #     self._flush_autosave()
        
    #     # Start calculation
    #     self.state.start_calculation()
    #     self._refresh_toolbar()
        
    #     try:
    #         # Ensure histogram snapshot
    #         if self.state.histogram and self.state.histogram_path:
    #             if not self.ctx.fatigue_service.has_histogram_snapshot(self.state.session_id):
    #                 self.state.update_progress(0.05, "Saving histogram...")
    #                 self.ctx.fatigue_service.snapshot_histogram(
    #                     session_id=self.state.session_id,
    #                     histogram=self.state.histogram,
    #                     source_path=self.state.histogram_path,
    #                     water_depth_ft=self.state.session.water_depth_ft
    #                 )
            
    #         self.state.update_progress(0.1, "Running analysis...")
            
    #         def progress_cb(progress: float, message: str):
    #             self.state.update_progress(0.1 + progress * 0.8, message)
    #             self._refresh_toolbar()
            
    #         # Run analysis
    #         analysis = await run.io_bound(
    #             self.ctx.fatigue_service.run_analysis,
    #             self.state.session_id,
    #             progress_cb
    #         )
            
    #         # Update state
    #         self.state.set_analysis(analysis)
            
    #         # Update charts
    #         self._update_charts()
    #         self._update_geometry_viz()

    #         ui.notify(
    #             f"Analysis complete: {analysis.remaining_life_years:.1f} years",
    #             type='positive'
    #         )
            
    #     except Exception as e:
    #         logger.error(f"Calculation failed: {e}", exc_info=True)
    #         self.state.set_error(str(e))
    #         ui.notify(f"Calculation failed: {e}", type='negative')
        
    #     finally:
    #         self.state.finish_calculation()
    #         self._refresh_toolbar()
    #         self._refresh_summary()

    async def on_calculate(self):
        """Run fatigue analysis."""
        if not self.state.can_calculate:
            try:
                ui.notify("Cannot calculate - check inputs", type='warning')
            except RuntimeError:
                pass
            return
        
        # Flush pending saves
        self._flush_autosave()
        
        # Start calculation
        self.state.start_calculation()
        self._refresh_toolbar()
        
        try:
            # Ensure histogram snapshot
            if self.state.histogram and self.state.histogram_path:
                if not self.ctx.fatigue_service.has_histogram_snapshot(self.state.session_id):
                    self.state.update_progress(0.05, "Saving histogram...")
                    self.ctx.fatigue_service.snapshot_histogram(
                        session_id=self.state.session_id,
                        histogram=self.state.histogram,
                        source_path=self.state.histogram_path,
                        water_depth_ft=self.state.session.water_depth_ft
                    )
            
            self.state.update_progress(0.1, "Running analysis...")
            
            def progress_cb(progress: float, message: str):
                self.state.update_progress(0.1 + progress * 0.8, message)
                self._refresh_toolbar()
            
            # Run analysis
            analysis = await run.io_bound(
                self.ctx.fatigue_service.run_analysis,
                self.state.session_id,
                progress_cb
            )
            
            # Update state
            self.state.set_analysis(analysis)
            
            # Update charts
            self._update_charts()
            self._update_geometry_viz()

            try:
                ui.notify(
                    f"Analysis complete: {analysis.remaining_life_years:.1f} years",
                    type='positive'
                )
            except RuntimeError:
                pass  # UI context destroyed, but calculation succeeded
            
        except Exception as e:
            logger.error(f"Calculation failed: {e}", exc_info=True)
            self.state.set_error(str(e))
            try:
                ui.notify(f"Calculation failed: {e}", type='negative')
            except RuntimeError:
                pass  # UI context destroyed
        
        finally:
            self.state.finish_calculation()
            self._refresh_toolbar()
            self._refresh_summary()
    
    # =======================================================================
    # CHART UPDATES
    # =======================================================================
    
    def _update_charts(self):
        """Update all charts with current analysis."""
        # Try to use ChartManager first (preferred)
        chart_manager = self.state.components.get('chart_manager')
        if chart_manager:
            chart_manager.update_all(immediate=True)
            return
        
        # Fallback to direct chart updates
        if not self.state.analysis:
            return
        
        analysis = self.state.analysis
        history = analysis.get_history()
        
        try:
            # Crack growth chart
            chart = self.state.components.get('crack_growth_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(analysis, history)
            
            # FAD chart
            chart = self.state.components.get('fad_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(None, analysis, history)
            
            # Delta K chart
            chart = self.state.components.get('delta_k_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(analysis, history)
            
            # Histogram chart
            if self.state.histogram:
                chart = self.state.components.get('histogram_chart')
                if chart and hasattr(chart, 'update'):
                    chart.update(self.state.histogram)
            
        except Exception as e:
            logger.error(f"Error updating charts: {e}")
    
    def _update_charts_with_analysis(self, analysis):
        """Update charts with a specific analysis (used for loading saved results)."""
        # Try to use ChartManager first
        chart_manager = self.state.components.get('chart_manager')
        if chart_manager:
            # Temporarily set analysis for chart manager to use
            old_analysis = self.state.analysis
            self.state.analysis = analysis
            chart_manager.update_all(immediate=True)
            self.state.analysis = old_analysis
            return
        
        # Fallback to direct updates
        if not analysis:
            return
        
        history = analysis.get_history()
        
        try:
            # Crack growth chart
            chart = self.state.components.get('crack_growth_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(analysis, history)
            
            # FAD chart
            chart = self.state.components.get('fad_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(None, analysis, history)
            
            # Delta K chart
            chart = self.state.components.get('delta_k_chart')
            if chart and hasattr(chart, 'update'):
                chart.update(analysis, history)
            
            # Histogram chart - load from session if available
            if self.state.histogram:
                chart = self.state.components.get('histogram_chart')
                if chart and hasattr(chart, 'update'):
                    chart.update(self.state.histogram)
            
        except Exception as e:
            logger.error(f"Error updating charts with analysis: {e}")
    
    def _update_geometry_viz(self):
        """Update geometry visualization with current state."""
        geom_viz = self.state.components.get('geometry_viz')
        if not geom_viz:
            return
        
        if not self.state.session:
            return
        
        session = self.state.session
        
        # Set pipe geometry
        geom_viz.set_geometry(
            od_mm=session.outer_diameter_mm,
            wt_mm=session.wall_thickness_mm
        )
        
        # Get crack location
        from app.services.fatigue.types import CrackLocation
        
        crack_location = CrackLocation.EXTERNAL
        if session.crack_location:
            try:
                crack_location = CrackLocation.from_string(session.crack_location)
            except:
                pass
        
        # Set initial crack
        geom_viz.set_crack(
            a_mm=session.initial_a_mm or 1.0,
            c_mm=(session.initial_2c_mm or 4.0) / 2,
            p_mm=session.embedment_p_mm or 0.0,
            location=crack_location
        )
        
        # If we have results, set history with real Kr/Lr from each step
        if self.state.has_result and self.state.analysis:
            analysis = self.state.analysis
            history = analysis.get_history()
            if history:
                if hasattr(history, 'to_dict'):
                    history = history.to_dict()
                else:
                    history = dict(history)
                
                # Extract actual Kr/Lr from history states
                if hasattr(analysis, 'history') and analysis.history:
                    states = getattr(analysis.history, 'states', [])
                    if states:
                        history['kr'] = [getattr(s, 'Kr', 0.0) for s in states]
                        history['lr'] = [getattr(s, 'Lr', 0.0) for s in states]
                
                geom_viz.set_history(history, crack_location)

    # =======================================================================
    # UI REFRESH
    # =======================================================================
    
    def _refresh_toolbar(self):
        toolbar = self.state.components.get('toolbar')
        if toolbar and hasattr(toolbar, 'refresh'):
            toolbar.refresh()
    
    def _refresh_summary(self):
        summary = self.state.components.get('summary_card')
        if summary and hasattr(summary, 'refresh'):
            summary.refresh()
    
    def _refresh_geometry_panel(self):
        panel = self.state.components.get('geometry_panel')
        if panel and hasattr(panel, 'update_calculated'):
            panel.update_calculated()
    
    def _refresh_material_panel(self):
        panel = self.state.components.get('material_panel')
        if panel and hasattr(panel, 'update_calculated'):
            panel.update_calculated()
    
    def _refresh_crack_panel(self):
        panel = self.state.components.get('crack_panel')
        if panel:
            if hasattr(panel, 'update_calculated'):
                panel.update_calculated()
            if hasattr(panel, '_update_active_props_display'):
                panel._update_active_props_display()
    
    # =======================================================================
    # UI STATE MANAGEMENT
    # =======================================================================
    
    def _update_ui_for_selections(self):
        """Update UI field states based on current selections."""
        self._ui_updating = True
        try:
            if not self.state.session:
                return
            
            session = self.state.session
            is_pipe_pipe = session.weld_type == 'B'
            is_embedded = session.crack_location in ('EMB', 'EPL')
            is_marine = session.environment == 'MARINE'
            
            # Material panel
            mat_panel = self.state.components.get('material_panel')
            if mat_panel and hasattr(mat_panel, 'set_active_weld_type'):
                mat_panel.set_active_weld_type(is_pipe_pipe)
            
            # SCF panel
            scf_panel = self.state.components.get('scf_panel')
            if scf_panel and hasattr(scf_panel, 'set_active_weld_type'):
                scf_panel.set_active_weld_type(is_pipe_pipe)
            
            # Crack panel - embedment
            crack_panel = self.state.components.get('crack_panel')
            if crack_panel and hasattr(crack_panel, 'set_embedment_enabled'):
                crack_panel.set_embedment_enabled(is_embedded)
            
            # Environment panel - cathodic
            env_panel = self.state.components.get('environment_panel')
            if env_panel and hasattr(env_panel, 'set_cathodic_enabled'):
                env_panel.set_cathodic_enabled(is_marine)
            
            self._update_geometry_viz()

        finally:
            self._ui_updating = False
    
    # =======================================================================
    # PANEL EXPANSION
    # =======================================================================
    
    def on_panel_expand(self, panel_name: str, expanded: bool):
        """Handle panel expansion."""
        if isinstance(expanded, (list, tuple)):
            expanded = expanded[0] if expanded else False
        self.state.expanded_panels[panel_name] = bool(expanded)





    def on_export_results(self):
        """Export analysis results."""
        if not self.state.has_result:
            ui.notify("No results to export", type='warning')
            return
        
        # TODO: Implement export functionality
        # For now, just show a notification
        ui.notify("Export functionality coming soon", type='info')

    def retry_save(self):
        """Retry failed save operation."""
        if self.state.save_status == 'error' and self._pending_updates:
            logger.info(f"Retrying save with updates: {list(self._pending_updates.keys())}")
            self._perform_autosave()
        elif not self._pending_updates:
            self.state.save_status = 'idle'
            self.state.save_error = None
            self._refresh_toolbar()
            ui.notify("Nothing to save", type='info')


    
    # ===============================================================================
    # PARIS LAW HANDLERS
    # ===============================================================================

    def on_paris_change(self, field: str, value):
        """Handle Paris law parameter change (user edit)."""
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Validate
        if field in ('paris_C1', 'paris_C2') and value <= 0:
            logger.warning(f"Invalid Paris C value: {value}")
            return
        if field in ('paris_m1', 'paris_m2') and value <= 0:
            logger.warning(f"Invalid Paris m value: {value}")
            return
        if field in ('paris_delta_K_th', 'paris_delta_K_trans') and value < 0:
            logger.warning(f"Invalid Paris threshold value: {value}")
            return
        
        # Update local state
        self.state.update_field(field, value)
        
        # Schedule save
        self._schedule_autosave(**{field: value})
        
        # Update modified indicator (no full refresh needed)
        env_panel = self.state.components.get('environment_panel')
        if env_panel and hasattr(env_panel, 'update_modified_indicator'):
            env_panel.update_modified_indicator()
        
        self._refresh_toolbar()
        logger.debug(f"Paris law parameter changed: {field}={value}")


    def on_paris_reset(self):
        """Reset Paris law parameters to standard (set all to NULL)."""
        if self._ui_updating:
            return
        
        # Set all Paris columns to NULL
        paris_fields = ['paris_C1', 'paris_m1', 'paris_C2', 'paris_m2',
                        'paris_delta_K_th', 'paris_delta_K_trans']
        
        updates = {}
        for f in paris_fields:
            self.state.update_field(f, None)
            updates[f] = None
        
        self._schedule_autosave(**updates)
        
        # Refresh panel (with _ui_updating to prevent loops)
        self._ui_updating = True
        try:
            env_panel = self.state.components.get('environment_panel')
            if env_panel and hasattr(env_panel, 'refresh'):
                env_panel.refresh()
        finally:
            self._ui_updating = False
        
        self._refresh_toolbar()
        logger.info("Paris law parameters reset to standard values")

    # ===============================================================================
    # FAD CONSTANTS HANDLERS
    # ===============================================================================

    # def on_constants_change(self, field: str, value):
    #     """
    #     Handle FAD constant change.
        
    #     NOTE: These ONLY affect the static FAD limit check, NOT crack growth rates!
        
    #     Args:
    #         field: One of 'primary_membrane_mpa', 'primary_bending_mpa', 'km_misalignment'
    #         value: New float value
    #     """
    #     if self._ui_updating:
    #         return
        
    #     value = self._extract_value(value, float)
    #     if value is None:
    #         return
        
    #     # Validate
    #     if field == 'primary_membrane_mpa' and value < 0:
    #         logger.warning(f"Invalid Pm0 value: {value}")
    #         return
    #     if field == 'primary_bending_mpa' and value < 0:
    #         logger.warning(f"Invalid Pb0 value: {value}")
    #         return
    #     if field == 'km_misalignment' and (value < 1.0 or value > 2.0):
    #         logger.warning(f"km should be between 1.0 and 2.0: {value}")
    #         # Don't reject, just warn
        
    #     # Update local state
    #     self.state.update_field(field, value)
        
    #     # Schedule save
    #     self._schedule_autosave(**{field: value})
        
    #     # Refresh UI
    #     self._refresh_toolbar()
        
    #     logger.debug(f"FAD constant changed: {field}={value}")


    # def on_constants_reset(self):
    #     """
    #     Reset FAD constants to application defaults (from fad_constants.py).
        
    #     NOTE: These ONLY affect the static FAD limit check, NOT crack growth rates!
        
    #     Sets values from fad_constants.py:
    #     - primary_membrane_mpa = PM0_DEFAULT (0.8 × 555 = 444)
    #     - primary_bending_mpa = PB0_DEFAULT (0.0)
    #     - km_misalignment = KM_DEFAULT (1.1)
    #     """
    #     if self._ui_updating:
    #         return
        
    #     from app.services.fatigue.fad_constants import PM0_DEFAULT, PB0_DEFAULT, KM_DEFAULT
        
    #     updates = {
    #         'primary_membrane_mpa': DESIGN_YIELD_MPA,  # OK 555 (what user sees)
    #         'primary_bending_mpa': PB0_DEFAULT,
    #         'km_misalignment': KM_DEFAULT,
    #     }
        
    #     # Update local state
    #     for field, value in updates.items():
    #         self.state.update_field(field, value)
        
    #     # Schedule save
    #     self._schedule_autosave(**updates)
        
    #     # Refresh UI
    #     self._refresh_toolbar()
        
    #     # Refresh control panel
    #     ctrl_panel = self.state.components.get('control_panel')
    #     if ctrl_panel and hasattr(ctrl_panel, 'refresh'):
    #         ctrl_panel.refresh()
        
    #     logger.info("FAD constants reset to application defaults")

    # ===============================================================================
    # FAD CONSTANTS HANDLERS
    # ===============================================================================

    def on_constants_change(self, field: str, value):
        """
        Handle FAD constant change (user edit).
        
        Fields:
        - primary_membrane_mpa: stores Design Yield (σ_y), Pm0 calculated as 0.8 × σ_y
        - primary_bending_mpa: stores Pb0 directly
        - km_misalignment: stores km directly
        """
        if self._ui_updating:
            return
        
        value = self._extract_value(value, float)
        if value is None:
            return
        
        # Validate
        if field == 'primary_membrane_mpa' and value <= 0:
            logger.warning(f"Invalid design yield value: {value}")
            return
        if field == 'primary_bending_mpa' and value < 0:
            logger.warning(f"Invalid Pb0 value: {value}")
            return
        if field == 'km_misalignment' and (value < 1.0 or value > 2.0):
            logger.warning(f"km should be between 1.0 and 2.0: {value}")
            # Don't reject, just warn
        
        # Update local state
        self.state.update_field(field, value)
        
        # Schedule save
        self._schedule_autosave(**{field: value})
        
        # Update modified indicator
        ctrl_panel = self.state.components.get('control_panel')
        if ctrl_panel and hasattr(ctrl_panel, 'update_fad_modified_indicator'):
            ctrl_panel.update_fad_modified_indicator()
        
        self._refresh_toolbar()
        logger.debug(f"FAD constant changed: {field}={value}")


    def on_constants_reset(self):
        """
        Reset FAD constants to application defaults.
        
        Resets:
        - primary_membrane_mpa = DESIGN_YIELD_MPA (555) - user sees σ_y
        - primary_bending_mpa = PB0_DEFAULT (0.0)
        - km_misalignment = KM_DEFAULT (1.1)
        """
        if self._ui_updating:
            return
        
        from app.services.fatigue.fad_constants import DESIGN_YIELD_MPA, PB0_DEFAULT, KM_DEFAULT
        
        updates = {
            'primary_membrane_mpa': DESIGN_YIELD_MPA,  # 555 (σ_y, not Pm0)
            'primary_bending_mpa': PB0_DEFAULT,         # 0.0
            'km_misalignment': KM_DEFAULT,              # 1.1
        }
        
        # Update local state
        for field, value in updates.items():
            self.state.update_field(field, value)
        
        # Schedule save
        self._schedule_autosave(**updates)
        
        # Refresh panel (with _ui_updating to prevent loops)
        self._ui_updating = True
        try:
            ctrl_panel = self.state.components.get('control_panel')
            if ctrl_panel and hasattr(ctrl_panel, 'refresh'):
                ctrl_panel.refresh()
        finally:
            self._ui_updating = False
        
        self._refresh_toolbar()
        logger.info("FAD constants reset to application defaults")

    # ===============================================================================
    # UPDATED ENVIRONMENT HANDLER
    # ===============================================================================

    def on_environment_change(self, field: str, value):
        """
        Handle environment/in_weld/cathodic change.
        Resets Paris law to new standard for the new environment settings.
        """
        if self._ui_updating:
            return
        
        if field == 'environment':
            value = self._extract_value(value, str)
        elif field == 'in_weld':
            value = self._extract_value(value, bool)
            value = 1 if value else 0
        elif field == 'cathodic_protection':
            value = self._extract_value(value, str)
        
        if value is None:
            return
        
        # 1. Update environment field
        self.state.update_field(field, value)
        
        # 2. Reset Paris to NULL (will derive from new environment)
        paris_fields = ['paris_C1', 'paris_m1', 'paris_C2', 'paris_m2', 
                        'paris_delta_K_th', 'paris_delta_K_trans']
        for f in paris_fields:
            self.state.update_field(f, None)
        
        # 3. Build save batch (env field + all Paris as NULL)
        updates = {field: value}
        for f in paris_fields:
            updates[f] = None
        
        self._schedule_autosave(**updates)
        
        # 4. Update UI visibility
        if field == 'environment':
            self._update_ui_for_selections()
        
        # 5. Refresh environment panel (with _ui_updating to prevent loops)
        self._ui_updating = True
        try:
            env_panel = self.state.components.get('environment_panel')
            if env_panel and hasattr(env_panel, 'refresh'):
                env_panel.refresh()
        finally:
            self._ui_updating = False
        
        self._refresh_toolbar()
    
    # Add to FatigueSingleHandlers class

    async def on_rename_session(self, new_name: str) -> None:
        """Handle session rename."""
        if not new_name or not new_name.strip():
            ui.notify("Name cannot be empty", type='warning')
            return
        
        new_name = new_name.strip()
        
        if self.state.session is None:
            return
        
        # Update in database
        self.ctx.fatigue_service.update_session(self.state.session.id, name=new_name)
        
        # Update local state
        self.state.session.name = new_name
        
        # Refresh toolbar to show new name
        self._refresh_toolbar()
        
        ui.notify(f"Renamed to '{new_name}'", type='positive')
        logger.info(f"Session renamed to: {new_name}")
