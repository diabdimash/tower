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
