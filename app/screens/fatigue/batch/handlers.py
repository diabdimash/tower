# app/screens/fatigue/batch/handlers.py
"""
Event handlers for batch fatigue analysis screen.

KEY PRINCIPLE: Use FatigueService as the ONLY data access layer.
Same methods as single mode = automatic synchronization.

Service methods used:
- create_batch() / get_batch()
- create_session() / update_session() / delete_session()
- get_batch_sessions() - returns List[SessionWithAnalysis]
- run_batch() / run_analysis()
- import_sessions_from_excel()
"""

import logging
import json
import uuid
from typing import Optional, Dict, Any, List, TYPE_CHECKING
from datetime import datetime
from pathlib import Path
import tempfile
import os
import atexit
import asyncio
import gc

from nicegui import ui, run

if TYPE_CHECKING:
    from app.app_context import AppContext
    from .state import FatigueBatchState
    from app.services.fatigue.fatigue_service import FatigueSession

logger = logging.getLogger(__name__)


class FatigueBatchHandlers:
    """
    Centralized event handlers for batch fatigue screen.
    
    Uses FatigueService methods directly - same as single mode.
    This ensures batch and single mode stay synchronized.
    """
    
    AUTOSAVE_DELAY_MS = 800
    
    def __init__(self, ctx: 'AppContext', state: 'FatigueBatchState'):
        self.ctx = ctx
        self.state = state
        self._service = ctx.fatigue_service
        
        # Per-session autosave timers (debounced)
        self._autosave_timers: Dict[str, ui.timer] = {}
        self._pending_updates: Dict[str, Dict[str, Any]] = {}  # session_id -> {field: value}
    
    # =======================================================================
    # BATCH LIFECYCLE
    # =======================================================================
    
    def load_batch(self, batch_id: str) -> bool:
        """
        Load batch data into state.
        
        Returns True on success, False on error.
        """
        try:
            # Get batch metadata
            batch_info = self._service.get_batch(batch_id)
            if not batch_info:
                ui.notify("Batch not found", type='warning')
                return False
            
            # Get all sessions in batch (returns SessionWithAnalysis)
            sessions = self._service.get_batch_sessions(batch_id)
            

            # Hydrate state
            self.state.hydrate(batch_id, batch_info, sessions)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to load batch: {e}", exc_info=True)
            ui.notify(f"Failed to load batch: {e}", type='negative')
            return False
    
    async def on_create_batch(self, name: str, description: str = None):
        """Create a new batch and navigate to it."""
        try:
            batch_id = self._service.create_batch(
                name=name,
                description=description,
                default_config=self.state.shared_defaults
            )
            
            ui.navigate.to(f'/fatigue/batch/{batch_id}')
            ui.notify(f"Created batch: {name}", type='positive')
            
        except Exception as e:
            logger.error(f"Failed to create batch: {e}")
            ui.notify(f"Failed to create batch: {e}", type='negative')
    
    async def on_rename_batch(self, new_name: str):
        """Rename current batch."""
        if not self.state.batch_id:
            return
        
        try:
            with self._service._db.get_connection() as conn:
                conn.execute("""
                    UPDATE fatigue_batch_sessions 
                    SET name = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (new_name, self.state.batch_id))
            
            self.state.batch_name = new_name
            self._refresh_toolbar()
            ui.notify("Batch renamed", type='positive')
            
        except Exception as e:
            logger.error(f"Failed to rename batch: {e}")
            ui.notify(f"Failed to rename: {e}", type='negative')
    
    async def on_delete_batch(self, delete_sessions: bool = False):
        """Delete current batch."""
        if not self.state.batch_id:
            return
        
        try:
            self._service.delete_batch(self.state.batch_id, delete_sessions=delete_sessions)
            ui.navigate.to('/fatigue')
            ui.notify("Batch deleted", type='positive')
            
        except Exception as e:
            logger.error(f"Failed to delete batch: {e}")
            ui.notify(f"Failed to delete: {e}", type='negative')
    
    def _refresh_sessions_from_db(self):
        """Refresh sessions list from database."""
        if not self.state.batch_id:
            return
        
        sessions = self._service.get_batch_sessions(self.state.batch_id)
        self.state.refresh_sessions(sessions)
    

    def on_session_field_change(self, session_id: str, field: str, value: Any):
        """Handle inline edit of a session field."""
        if value is None:
            return
        
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        if session_id not in self._pending_updates:
            self._pending_updates[session_id] = {}
        self._pending_updates[session_id][field] = value
        
        # Update local state immediately
        session_item = self.state.get_session(session_id)
        if session_item and hasattr(session_item.session, field):
            setattr(session_item.session, field, value)
        
        # Show saving status
        self.state.session_save_status[session_id] = 'saving'
        self._refresh_save_status()
        
        # Schedule debounced save
        self._schedule_autosave(session_id)
        
        # Refresh table (NOT quick_edit)
        self._refresh_table()
    
    def _schedule_autosave(self, session_id: str):
        """Schedule autosave for specific session."""
        # Cancel existing timer for this session
        if session_id in self._autosave_timers:
            self._autosave_timers[session_id].cancel()
        
        # Schedule new save
        self._autosave_timers[session_id] = ui.timer(
            self.AUTOSAVE_DELAY_MS / 1000,
            lambda sid=session_id: self._perform_autosave(sid),
            once=True
        )
    

    def _perform_autosave(self, session_id: str):
        """Actually save session to database."""
        updates = self._pending_updates.pop(session_id, {})
        if not updates:
            self.state.session_save_status[session_id] = 'idle'
            self._refresh_save_status()
            return
        
        try:
            self._service.update_session(session_id, **updates)
            self.state.session_save_status[session_id] = 'saved'
            logger.debug(f"Batch auto-saved session {session_id}: {list(updates.keys())}")
            
            self._refresh_save_status()
            
            # ===============================================================
            # REFRESH STATE TO GET UPDATED needs_recalc STATUS
            # ===============================================================
            self._refresh_sessions_from_db()  # Reload from DB with fresh needs_recalc
            self._refresh_table()              # Update table to show new status
            
            # Reset save indicator to idle after delay
            ui.timer(2.0, lambda sid=session_id: self._reset_save_status(sid), once=True)
            
        except Exception as e:
            logger.error(f"Batch auto-save failed for {session_id}: {e}")
            self.state.session_save_status[session_id] = 'error'
            self._refresh_save_status()
    
    def _refresh_save_status(self):
        """Refresh the save status indicator."""
        refresh_fn = self.state.components.get('save_status_refresh')
        if refresh_fn:
            try:
                refresh_fn()
            except Exception:
                pass  # Panel may have been rebuilt

    def _reset_save_status(self, session_id: str):
        """Reset save status to idle."""
        if self.state.session_save_status.get(session_id) in ('saved', 'error'):
            self.state.session_save_status[session_id] = 'idle'
            self._refresh_save_status()
    
    def _flush_all_autosave(self):
        """Force immediate save of all pending changes."""
        # Cancel all timers
        for session_id, timer in list(self._autosave_timers.items()):
            timer.cancel()
        self._autosave_timers.clear()
        
        # Save all pending
        for session_id in list(self._pending_updates.keys()):
            self._perform_autosave(session_id)
    
    # =======================================================================
    # SHARED SETTINGS
    # =======================================================================
    
    def on_shared_setting_change(self, field: str, value: Any):
        """Handle shared setting change."""
        if value is None:
            return
        
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        
        self.state.shared_defaults[field] = value
        
        # Special handling for histogram path
        if field == 'histogram_dataset_id':
            self.state.histogram_path = value
        
        # Save to batch config in DB
        self._save_batch_defaults()
        self._refresh_toolbar()
    
    def on_histogram_path_change(self, path: str):
        """Handle histogram path change."""
        self.state.histogram_path = path
        self.state.shared_defaults['histogram_dataset_id'] = path
        self._save_batch_defaults()
        self._refresh_toolbar()
        self._refresh_settings()
    
    def _save_batch_defaults(self):
        """Save shared defaults to batch record."""
        if not self.state.batch_id:
            return
        
        try:
            with self._service._db.get_connection() as conn:
                conn.execute("""
                    UPDATE fatigue_batch_sessions 
                    SET default_config_json = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (json.dumps(self.state.shared_defaults), self.state.batch_id))
        except Exception as e:
            logger.error(f"Failed to save batch defaults: {e}")
    
    async def on_apply_to_selected(self):
        """Apply shared settings to selected sessions."""
        if not self.state.has_selection:
            ui.notify("No sessions selected", type='warning')
            return
        
        # Get fields to apply (exclude per-session fields)
        from .state import PER_SESSION_FIELDS
        apply_fields = {
            k: v for k, v in self.state.shared_defaults.items()
            if k not in PER_SESSION_FIELDS
        }
        
        # Add histogram if set
        if self.state.histogram_path:
            apply_fields['histogram_dataset_id'] = self.state.histogram_path
        
        count = 0
        for session_id in self.state.selected_session_ids:
            try:
                self._service.update_session(session_id, **apply_fields)
                count += 1
            except Exception as e:
                logger.error(f"Failed to update session {session_id}: {e}")
        
        self._refresh_sessions_from_db()
        self._refresh_all()
        ui.notify(f"Applied settings to {count} sessions", type='positive')
    
    async def on_apply_to_all(self):
        """Apply shared settings to ALL sessions in batch."""
        from .state import PER_SESSION_FIELDS
        apply_fields = {
            k: v for k, v in self.state.shared_defaults.items()
            if k not in PER_SESSION_FIELDS
        }
        
        if self.state.histogram_path:
            apply_fields['histogram_dataset_id'] = self.state.histogram_path
        
        count = 0
        for item in self.state.sessions:
            try:
                self._service.update_session(item.session.id, **apply_fields)
                count += 1
            except Exception as e:
                logger.error(f"Failed to update session {item.session.id}: {e}")
        
        self._refresh_sessions_from_db()
        self._refresh_all()
        ui.notify(f"Applied settings to {count} sessions", type='positive')
    
    # =======================================================================
    # IMPORT & ADD SESSIONS
    # =======================================================================
    
    async def on_import_excel(self, file_path: str):
        """Import sessions from Excel file."""
        if not self.state.batch_id:
            ui.notify("No batch loaded", type='warning')
            return
        
        try:
            # Use service's import method
            imported, error_count, errors = self._service.import_sessions_from_excel(
                batch_id=self.state.batch_id,
                filepath=Path(file_path),
                default_config=None
            )
            
            # Refresh state
            self._refresh_sessions_from_db()
            self._refresh_all()
            
            # Notify
            if imported > 0:
                msg = f"Imported {imported} sessions"
                if error_count > 0:
                    msg += f" ({error_count} errors)"
                    ui.notify(msg, type='warning')
                    for err in errors[:3]:
                        ui.notify(err, type='warning', timeout=5000)
                else:
                    ui.notify(msg, type='positive')
            else:
                ui.notify(f"No sessions imported. {error_count} errors.", type='negative')
                for err in errors[:5]:
                    ui.notify(err, type='warning', timeout=5000)
            
        except Exception as e:
            logger.error(f"Import failed: {e}", exc_info=True)
            ui.notify(f"Import failed: {e}", type='negative')
    
    async def on_upload_file(self, e):
        """Handle file upload event from ui.upload."""
        
        
        tmp_path = None
        try:
            # Create temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                tmp.write(e.content.read())
                tmp_path = tmp.name
            
            # Import (file is closed now)
            await self.on_import_excel(tmp_path)
            
        except Exception as ex:
            logger.error(f"Upload failed: {ex}")
            ui.notify(f"Upload failed: {ex}", type='negative')
        
        finally:
            # Cleanup - with retry for Windows file locking
            if tmp_path:
                try:
                    gc.collect()  # Force garbage collection to release file handles
                    
                    # Small delay to allow file handles to be released
                    
                    await asyncio.sleep(0.1)
                    
                    Path(tmp_path).unlink(missing_ok=True)
                except PermissionError:
                    # On Windows, file may still be locked - schedule deletion for later
                    try:
                        
                        atexit.register(lambda p=tmp_path: Path(p).unlink(missing_ok=True))
                    except Exception:
                        pass  # Give up - OS will clean temp folder eventually
                except Exception:
                    pass  # Ignore cleanup errors
    
    async def on_add_session_manual(self, name: str, data: Dict[str, Any]):
        """Add a single session manually."""
        if not self.state.batch_id:
            ui.notify("No batch loaded", type='warning')
            return
        
        try:
            
            # Create session using service (same method as single mode)
            session_id = self._service.create_session(
                name=name,
                batch_id=self.state.batch_id,
                **data
            )
            
            # Refresh
            self._refresh_sessions_from_db()
            self._refresh_all()
            
            ui.notify(f"Added session: {name}", type='positive')
            return session_id
            
        except Exception as e:
            logger.error(f"Failed to add session: {e}")
            ui.notify(f"Failed to add session: {e}", type='negative')
            return None
    
    async def on_delete_selected(self):
        """Delete selected sessions."""
        if not self.state.has_selection:
            ui.notify("No sessions selected", type='warning')
            return
        
        count = len(self.state.selected_session_ids)
        
        try:
            for session_id in list(self.state.selected_session_ids):
                self._service.delete_session(session_id)
            
            self.state.deselect_all()
            self._refresh_sessions_from_db()
            self._refresh_all()
            
            ui.notify(f"Deleted {count} sessions", type='positive')
            
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            ui.notify(f"Delete failed: {e}", type='negative')
    
    async def on_delete_session(self, session_id: str):
        """Delete a single session."""
        try:
            self._service.delete_session(session_id)
            
            # Clear from selection/focus
            self.state.deselect_session(session_id)
            if self.state.focused_session_id == session_id:
                self.state.focus_session(None)
            
            self._refresh_sessions_from_db()
            self._refresh_all()
            
            ui.notify("Session deleted", type='positive')
            
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            ui.notify(f"Delete failed: {e}", type='negative')
    
    # =======================================================================
    # SELECTION HANDLERS
    # =======================================================================
    
    def on_toggle_selection(self, session_id: str):
        """Toggle session selection."""
        self.state.toggle_selection(session_id)
        self._refresh_table()
        self._refresh_toolbar()
        self._refresh_quick_edit()
    
    def on_select_all(self, checked: bool):
        """Select/deselect all filtered sessions."""
        if checked:
            self.state.select_all_filtered()
        else:
            self.state.deselect_all()
        self._refresh_table()
        self._refresh_toolbar()
        self._refresh_quick_edit()
    
    def on_focus_session(self, session_id: str):
        """Focus a session for quick-edit panel."""
        self.state.focus_session(session_id)
        self._refresh_quick_edit()
    
    def on_sort_change(self, column: str):
        """Handle sort column change."""
        if self.state.sort_column == column:
            self.state.sort_ascending = not self.state.sort_ascending
        else:
            self.state.sort_column = column
            self.state.sort_ascending = True
        self._refresh_table()
    
    def on_filter_change(self, status: Optional[str]):
        """Handle filter change."""
        self.state.filter_status = status
        self._refresh_table()
    
    def on_search_change(self, query: str):
        """Handle search query change."""
        self.state.search_query = query
    
    async def on_run_batch(self, workers: int = 4):
        """Run calculation for all sessions that need it."""
        if not self.state.can_run:
            if not self.state.histogram_path:
                ui.notify("Set histogram path first", type='warning')
            elif self.state.needs_calc_count == 0:
                ui.notify("All sessions already calculated", type='info')
            else:
                ui.notify("Cannot run batch", type='warning')
            return
        
        # Flush any pending saves first
        self._flush_all_autosave()
        
        # Ensure all sessions have histogram path

        # NEW (always apply current histogram):
        if self.state.histogram_path:
            for item in self.state.sessions:
                self._service.update_session(
                    item.session.id,
                    histogram_dataset_id=self.state.histogram_path,
                    water_depth_ft=self.state.shared_defaults.get('water_depth_ft', 5000)
                )
        
        self.state.start_run(self.state.needs_calc_count)
        self._refresh_all()
        
        try:
            def progress_cb(current: int, total: int, name: str):
                self.state.update_run_progress(current, name)
                self._refresh_progress()
                self._refresh_toolbar()
            
            # Use service's batch runner
            results = await run.io_bound(
                self._service.run_batch,
                self.state.batch_id,
                progress_cb
            )
            
            # Record errors
            for r in results.get('results', []):
                if r.get('status') == 'error':
                    self.state.add_run_error(
                        r.get('session_id', ''),
                        r.get('name', '?'),
                        r.get('error', 'Unknown error')
                    )
            
            # Show result
            completed = results.get('completed', 0)
            failed = results.get('failed', 0)
            total = results.get('total', 0)
            
            if failed == 0:
                ui.notify(f"Batch complete: {completed}/{total} successful", type='positive')
            else:
                ui.notify(f"Batch complete: {completed}/{total} successful, {failed} failed", type='warning')
            
        except Exception as e:
            logger.error(f"Batch execution failed: {e}", exc_info=True)
            ui.notify(f"Batch failed: {e}", type='negative')
        
        finally:
            self.state.finish_run()
            self._refresh_sessions_from_db()
            self._refresh_all()
    
    async def on_run_selected(self):
        """Run calculation for selected sessions only."""
        if not self.state.has_selection:
            ui.notify("No sessions selected", type='warning')
            return
        
        if not self.state.histogram_path:
            ui.notify("Set histogram path first", type='warning')
            return
        
        # Flush pending saves
        self._flush_all_autosave()
        
        selected = self.state.get_selected_sessions()
        needs_calc = [s for s in selected if s.analysis is None or s.needs_recalc]
        
        if not needs_calc:
            ui.notify("Selected sessions already calculated", type='info')
            return
        
        self.state.start_run(len(needs_calc))
        self._refresh_all()
        
        completed = 0  # Track outside try block
        total = len(needs_calc)

        try:
            for i, item in enumerate(needs_calc):
                if self.state.cancel_requested:
                    break
                
                self.state.update_run_progress(i + 1, item.session.name)
                self._refresh_progress()
                self._refresh_toolbar()
                
                try:
                    # Ensure histogram path
                    if not item.session.histogram_dataset_id:
                        self._service.update_session(
                            item.session.id,
                            histogram_dataset_id=self.state.histogram_path,
                            water_depth_ft=self.state.shared_defaults.get('water_depth_ft', 5000)
                        )
                    
                    await run.io_bound(
                        self._service.run_analysis,
                        item.session.id
                    )
                    completed += 1
                except Exception as e:
                    self.state.add_run_error(item.session.id, item.session.name, str(e))
            
            ui.notify(f"Completed {completed}/{total}", type='positive')
        except Exception as e:
            logger.error(f"Run selected failed: {e}")
            try:
                ui.notify(f"Run failed: {e}", type='negative')
            except RuntimeError:
                pass  # Context already gone
                
        finally:
            self.state.finish_run()
            self._refresh_sessions_from_db()
            self._safe_refresh_all()
            
    def _safe_refresh_all(self):
        """Refresh all components, ignoring context errors."""
        try:
            self._refresh_all()
        except RuntimeError as e:
            if "deleted" in str(e):
                logger.debug("UI context lost during refresh - ignoring")
            else:
                raise

    async def on_run_single(self, session_id: str):
        """Run calculation for a single session."""
        item = self.state.get_session(session_id)
        if not item:
            return
        
        if not self.state.histogram_path:
            ui.notify("Set histogram path first", type='warning')
            return
        
        try:
            # Ensure histogram path
            if not item.session.histogram_dataset_id:
                self._service.update_session(
                    session_id,
                    histogram_dataset_id=self.state.histogram_path,
                    water_depth_ft=self.state.shared_defaults.get('water_depth_ft', 5000)
                )
            
            ui.notify(f"Running {item.session.name}...", type='info')
            
            await run.io_bound(self._service.run_analysis, session_id)
            

            # Get updated result BEFORE refreshing UI
            sessions = self._service.get_batch_sessions(self.state.batch_id)
            updated = next((s for s in sessions if s.session.id == session_id), None)
            
            # Show notification BEFORE refresh (while UI context still exists)
            if updated and updated.analysis:
                ui.notify(
                    f"{updated.session.name}: {updated.analysis.remaining_life_years:.1f} years",
                    type='positive'
                )
            else:
                ui.notify(f"Analysis complete", type='positive')
            
            # NOW refresh UI (this destroys the button context)
            self._refresh_sessions_from_db()
            self._refresh_all()
            
        except Exception as e:
            logger.error(f"Run failed for {session_id}: {e}")
            ui.notify(f"Run failed: {e}", type='negative')
    
    def on_cancel_batch(self):
        """Request batch cancellation."""
        self.state.cancel_requested = True
        ui.notify("Cancellation requested...", type='info')
    
    # =======================================================================
    # PRESETS
    # =======================================================================
    
    async def on_create_preset(self, name: str, description: str, config: dict):
        """Create a new preset."""
        import json
        import uuid
        
        try:
            preset_id = f"preset_{uuid.uuid4().hex[:12]}"
            with self._service._db.get_connection() as conn:
                conn.execute("""
                    INSERT INTO fatigue_presets (id, name, description, preset_type, config_json)
                    VALUES (?, ?, ?, ?, ?)
                """, (preset_id, name, description, 'detailed', json.dumps(config)))
            
            ui.notify(f"Created preset: {name}", type='positive')
            return preset_id
        except Exception as e:
            logger.error(f"Failed to create preset: {e}")
            ui.notify(f"Failed to create: {e}", type='negative')
            return None
    
    async def on_update_preset(self, preset_id: str, name: str, description: str, config: dict):
        """Update an existing preset."""
        import json
        
        try:
            with self._service._db.get_connection() as conn:
                conn.execute("""
                    UPDATE fatigue_presets 
                    SET name = ?, description = ?, config_json = ?
                    WHERE id = ? AND is_default = 0
                """, (name, description, json.dumps(config), preset_id))
            
            ui.notify(f"Updated preset: {name}", type='positive')
        except Exception as e:
            logger.error(f"Failed to update preset: {e}")
            ui.notify(f"Failed to update: {e}", type='negative')
    
    
    def get_presets(self, preset_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get available presets from database."""
        try:
            with self._service._db.get_connection() as conn:
                if preset_type:
                    cursor = conn.execute(
                        "SELECT * FROM fatigue_presets WHERE preset_type = ? ORDER BY name",
                        (preset_type,)
                    )
                else:
                    cursor = conn.execute(
                        "SELECT * FROM fatigue_presets ORDER BY preset_type, name"
                    )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to load presets: {e}")
            return []
    
    def on_load_preset(self, preset_id: str):
        """Load a preset into shared defaults."""
        try:
            with self._service._db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT config_json, name FROM fatigue_presets WHERE id = ?",
                    (preset_id,)
                )
                row = cursor.fetchone()
                if row:
                    config = json.loads(row['config_json'])
                    self.state.apply_preset(config)
                    self._save_batch_defaults()
                    self._refresh_settings()
                    self._refresh_toolbar()
                    ui.notify(f"Loaded preset: {row['name']}", type='positive')
        except Exception as e:
            logger.error(f"Failed to load preset: {e}")
            ui.notify(f"Failed to load preset: {e}", type='negative')
    
    async def on_save_preset(
        self,
        name: str,
        description: str = None,
        preset_type: str = 'simple'
    ):
        """Save current shared defaults as a preset."""
        from .state import SIMPLE_PRESET_FIELDS, DETAILED_PRESET_FIELDS
        
        # Get fields to save based on type
        if preset_type == 'simple':
            config = {k: v for k, v in self.state.shared_defaults.items() if k in SIMPLE_PRESET_FIELDS}
        else:
            config = {k: v for k, v in self.state.shared_defaults.items() if k in DETAILED_PRESET_FIELDS}
        
        try:
            preset_id = f"preset_{uuid.uuid4().hex[:12]}"
            with self._service._db.get_connection() as conn:
                conn.execute("""
                    INSERT INTO fatigue_presets (id, name, description, preset_type, config_json)
                    VALUES (?, ?, ?, ?, ?)
                """, (preset_id, name, description, preset_type, json.dumps(config)))
            
            ui.notify(f"Saved preset: {name}", type='positive')
            return preset_id
            
        except Exception as e:
            logger.error(f"Failed to save preset: {e}")
            ui.notify(f"Failed to save preset: {e}", type='negative')
            return None
    
    async def on_delete_preset(self, preset_id: str):
        """Delete a preset."""
        try:
            with self._service._db.get_connection() as conn:
                # Don't delete default presets
                cursor = conn.execute(
                    "SELECT is_default FROM fatigue_presets WHERE id = ?",
                    (preset_id,)
                )
                row = cursor.fetchone()
                if row and row['is_default']:
                    ui.notify("Cannot delete default presets", type='warning')
                    return
                
                conn.execute("DELETE FROM fatigue_presets WHERE id = ?", (preset_id,))
            ui.notify("Preset deleted", type='positive')
        except Exception as e:
            logger.error(f"Failed to delete preset: {e}")
            ui.notify(f"Failed to delete: {e}", type='negative')
    

    # ===========================================================================
    # PRESET TRACKING METHODS
    # ===========================================================================
    
    def get_preset_info(self, preset_id: str) -> Optional[Dict[str, Any]]:
        """
        Get preset information for display in UI.
        
        Args:
            preset_id: Preset ID to look up
            
        Returns:
            Dict with id, name, description, config_json, etc.
            or None if preset not found (deleted)
            
        Usage in UI:
            >>> preset = handlers.get_preset_info(session.applied_preset_id)
            >>> if preset:
            ...     ui.label(f"Preset: {preset['name']}")
            ... else:
            ...     ui.label("Preset: (deleted)")
        """
        if not preset_id:
            return None
        return self._service.get_preset(preset_id)
    
    def check_modified_from_preset(self, session: 'FatigueSession') -> bool:
        """
        Check if session has been modified from its applied preset.
        
        This is the main check for showing the "Modified" badge.
        
        Args:
            session: FatigueSession to check
            
        Returns:
            True if session values differ from preset
            False if:
              - No preset applied (applied_preset_id is None)
              - Preset was deleted (graceful handling)
              - All values match preset
              
        Usage:
            >>> if handlers.check_modified_from_preset(session):
            ...     ui.badge('Modified', color='orange')
        """
        # No preset applied
        if not session.applied_preset_id:
            return False
        
        # Get preset config (returns None if deleted)
        preset_config = self._service.get_preset_config(session.applied_preset_id)
        if not preset_config:
            # Preset was deleted - treat as NOT modified (graceful handling)
            # User can still see "(deleted)" indicator but no confusing badge
            return False
        
        # Import here to avoid circular imports
        from app.services.fatigue.preset_utils import is_session_modified_from_preset
        
        return is_session_modified_from_preset(session, preset_config)
    
    def get_preset_modification_summary(
        self, 
        session: 'FatigueSession'
    ) -> Optional[str]:
        """
        Get human-readable modification summary for tooltip.
        
        Args:
            session: FatigueSession to check
            
        Returns:
            Summary string like "3 fields: Yield (P-P), Max Years, +1 more"
            or None if not modified
            
        Usage:
            >>> summary = handlers.get_preset_modification_summary(session)
            >>> if summary:
            ...     badge.tooltip(summary)
        """
        if not session.applied_preset_id:
            return None
        
        preset_config = self._service.get_preset_config(session.applied_preset_id)
        if not preset_config:
            return None
        
        from app.services.fatigue.preset_utils import get_modification_summary
        
        return get_modification_summary(session, preset_config)
    
    def get_modification_details(
        self, 
        session: 'FatigueSession'
    ) -> Optional[list]:
        """
        Get detailed list of modifications for dialog display.
        
        Args:
            session: FatigueSession to check
            
        Returns:
            List of strings like ["Yield (P-P): 555 -> 560", ...]
            or None if not modified
            
        Usage:
            >>> details = handlers.get_modification_details(session)
            >>> if details:
            ...     for line in details:
            ...         ui.label(line)
        """
        if not session.applied_preset_id:
            return None
        
        preset_config = self._service.get_preset_config(session.applied_preset_id)
        if not preset_config:
            return None
        
        from app.services.fatigue.preset_utils import format_modification_details
        
        details = format_modification_details(session, preset_config)
        return details if details else None
    
    async def reset_session_to_preset(self, session_id: str) -> bool:
        """
        Reset session values to its applied preset.
        
        This re-applies the preset while keeping the preset reference.
        
        Args:
            session_id: Session to reset
            
        Returns:
            True if successful
            False if no preset applied or preset was deleted
            
        Usage:
            >>> await handlers.reset_session_to_preset(session.id)
        """
        session = self._service.get_session(session_id)
        if not session:
            ui.notify('Session not found', type='warning')
            return False
            
        if not session.applied_preset_id:
            ui.notify('No preset to reset to', type='warning')
            return False
        
        # Re-apply the preset (keeps the same applied_preset_id)
        success = self._service.apply_preset_to_session(
            session_id, 
            session.applied_preset_id,
            track_reference=True
        )
        
        if success:
            ui.notify('Reset to preset', type='positive')
            # Refresh state
            self._refresh_sessions_from_db()
            self._refresh_all()
        else:
            ui.notify('Preset not found - may have been deleted', type='warning')
        
        return success
    
    async def apply_preset_to_selected(self, preset_id: str) -> None:
        """
        Apply preset to all currently selected sessions.
        
        This is called from the "Apply to Selected" button.
        
        Args:
            preset_id: Preset to apply
        """
        selected = list(self.state.selected_session_ids)
        if not selected:
            ui.notify('No sessions selected', type='info')
            return
        
        if not preset_id:
            ui.notify('No preset selected', type='info')
            return
        
        count = self._service.apply_preset_to_sessions(
            selected, 
            preset_id,
            track_reference=True
        )
        
        if count > 0:
            ui.notify(f'Applied preset to {count} session(s)', type='positive')
            self._refresh_sessions_from_db()
            self._refresh_all()
        else:
            ui.notify('Failed to apply preset', type='negative')
    
    async def apply_preset_to_all(self, preset_id: str) -> None:
        """
        Apply preset to ALL sessions in the batch.
        
        This is called from the "Apply to All" button.
        
        Args:
            preset_id: Preset to apply
        """
        all_ids = [s.session.id for s in self.state.sessions]
        if not all_ids:
            ui.notify('No sessions in batch', type='info')
            return
        
        if not preset_id:
            ui.notify('No preset selected', type='info')
            return
        
        count = self._service.apply_preset_to_sessions(
            all_ids, 
            preset_id,
            track_reference=True
        )
        
        if count > 0:
            ui.notify(f'Applied preset to all {count} session(s)', type='positive')
            self._refresh_sessions_from_db()
            self._refresh_all()
        else:
            ui.notify('Failed to apply preset', type='negative')
    
    async def clear_preset_from_session(self, session_id: str) -> None:
        """
        Clear preset reference from a session ("detach from preset").
        
        This does NOT change any values, just removes the tracking reference.
        The "Modified" badge and preset info will disappear.
        
        Args:
            session_id: Session to detach
        """
        self._service.clear_preset_reference(session_id)
        ui.notify('Detached from preset', type='info')
        self._refresh_sessions_from_db()
        self._refresh_all()


    async def on_export_results(self, format: str = 'xlsx'):
        """Export batch results to file matching the input format."""
        if self.state.complete_count == 0:
            ui.notify("No results to export", type='warning')
            return
        
        try:
            import tempfile
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            ws = wb.active
            ws.title = 'Output'
            
            # ===============================================================
            # HEADER ROWS (matching input format)
            # ===============================================================
            # Row 2: Title
            ws['B2'] = 'BS 7910'
            ws['B2'].font = Font(bold=True, size=14)
            
            # Row 3: Batch name
            ws['B3'] = self.state.batch_name or 'Fatigue Assessment'
            ws['B3'].font = Font(bold=True)
            
            # Row 4: Main headers
            headers_row4 = [
                'Joint #', 'Weld ID', 'Flaw size', '', 'Embedment', 'Type', 'Zone',
                'aend', '2cend', 'Nc', 'Life to Frac', 'Failure Mode'
            ]
            for col, header in enumerate(headers_row4, 1):
                cell = ws.cell(row=4, column=col, value=header)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')
            
            # Row 5: Sub-headers
            headers_row5 = ['', '', 'a', '2c', 'p', '', '', '', '', '', '', '']
            for col, header in enumerate(headers_row5, 1):
                cell = ws.cell(row=5, column=col, value=header)
                cell.font = Font(italic=True)
                cell.alignment = Alignment(horizontal='center')
            
            # ===============================================================
            # DATA ROWS (starting row 6)
            # ===============================================================
            for row_idx, item in enumerate(self.state.sessions, 6):
                s = item.session
                a = item.analysis
                
                # Input columns
                ws.cell(row=row_idx, column=1, value=s.name)  # Joint #
                ws.cell(row=row_idx, column=2, value=s.weld_type)  # Weld ID
                ws.cell(row=row_idx, column=3, value=s.initial_a_mm)  # a
                ws.cell(row=row_idx, column=4, value=s.initial_2c_mm)  # 2c
                ws.cell(row=row_idx, column=5, value=s.embedment_p_mm if s.embedment_p_mm else '')  # p
                ws.cell(row=row_idx, column=6, value=s.crack_location)  # Type
                ws.cell(row=row_idx, column=7, value=s.zone)  # Zone
                
                # Output columns (if analysis exists)
                if a:
                    ws.cell(row=row_idx, column=8, value=round(a.final_a_mm, 4))  # aend
                    ws.cell(row=row_idx, column=9, value=round(a.final_2c_mm, 4))  # 2cend
                    ws.cell(row=row_idx, column=10, value=a.cycles_to_failure)  # Nc
                    ws.cell(row=row_idx, column=11, value=round(a.remaining_life_years, 2))  # Life to Frac
                    ws.cell(row=row_idx, column=12, value=a.failure_mode)  # Failure Mode
                else:
                    # Mark as pending
                    ws.cell(row=row_idx, column=11, value='PENDING')
                
                # Center align data columns
                for col in range(2, 13):
                    cell = ws.cell(row=row_idx, column=col)
                    cell.alignment = Alignment(horizontal='center')
            
            # ===============================================================
            # COLUMN WIDTHS
            # ===============================================================
            column_widths = [12, 10, 8, 8, 10, 8, 8, 10, 10, 14, 12, 14]
            for col, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(col)].width = width
            
            # ===============================================================
            # SUMMARY SHEET
            # ===============================================================
            ws_summary = wb.create_sheet('Summary')
            
            summary_data = [
                ['Batch Summary', ''],
                ['', ''],
                ['Batch Name', self.state.batch_name],
                ['Export Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['', ''],
                ['Total Sessions', self.state.total_count],
                ['Completed', self.state.complete_count],
                ['Pending', self.state.pending_count],
                ['Needs Recalc', self.state.needs_calc_count],
                ['', ''],
                ['Settings', ''],
                ['Histogram Path', self.state.histogram_path or 'Not set'],
                ['Water Depth (ft)', self.state.shared_defaults.get('water_depth_ft', 'N/A')],
            ]
            
            for row_idx, (label, value) in enumerate(summary_data, 1):
                ws_summary.cell(row=row_idx, column=1, value=label)
                ws_summary.cell(row=row_idx, column=2, value=value)
                if row_idx == 1 or label in ['Settings']:
                    ws_summary.cell(row=row_idx, column=1).font = Font(bold=True)
            
            ws_summary.column_dimensions['A'].width = 20
            ws_summary.column_dimensions['B'].width = 40
            
            # ===============================================================
            # SAVE AND DOWNLOAD
            # ===============================================================
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                wb.save(tmp.name)
                
                # Clean filename
                batch_name_clean = ''.join(c if c.isalnum() or c in '-_' else '_' for c in (self.state.batch_name or 'batch'))
                filename = f"fatigue_{batch_name_clean}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                
                ui.download(tmp.name, filename)
            
            ui.notify(f"Exported {len(self.state.sessions)} sessions", type='positive')
            
        except Exception as e:
            logger.error(f"Export failed: {e}", exc_info=True)
            ui.notify(f"Export failed: {e}", type='negative')
    

    async def on_download_template(self):
        """Download Excel import template."""
        try:
            import tempfile
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            ws = wb.active
            ws.title = 'Input'
            
            # ===============================================================
            # HEADER ROWS
            # ===============================================================
            ws['B2'] = 'BS 7910'
            ws['B3'] = 'Main Tube'
            
            # Row 4: Main headers
            headers = ['Joint #', 'Weld ID', 'Flaw size', '', 'Embedment', 'Type', 'Zone', 'Life to Frac']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=4, column=col, value=header)
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')
            
            # Row 5: Sub-headers
            sub_headers = ['', '', 'a', '2c', 'p', '', '', '']
            for col, header in enumerate(sub_headers, 1):
                cell = ws.cell(row=5, column=col, value=header)
                cell.font = Font(italic=True)
                cell.alignment = Alignment(horizontal='center')
            
            # ===============================================================
            # EXAMPLE DATA
            # ===============================================================
            example_data = [
                ['J-001', 'B', 0.5, 2.0, 0, 'EXT', 'A', ''],
                ['J-002', 'B', 1.0, 4.0, 0, 'INT', 'A', ''],
                ['J-003', 'A', 1.3, 56, 2.2, 'EMB', 'B', ''],
            ]
            
            for row_idx, row_data in enumerate(example_data, 6):
                for col_idx, value in enumerate(row_data, 1):
                    ws.cell(row=row_idx, column=col_idx, value=value)
            
            # ===============================================================
            # COLUMN WIDTHS
            # ===============================================================
            column_widths = [12, 10, 8, 8, 10, 8, 8, 12]
            for col, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(col)].width = width
            
            # ===============================================================
            # INSTRUCTIONS SHEET
            # ===============================================================
            ws_inst = wb.create_sheet('Instructions')
            instructions = [
                ['Column', 'Description', 'Required', 'Valid Values'],
                ['Joint #', 'Joint identifier', 'Yes', 'Any text'],
                ['Weld ID', 'Weld type', 'No', 'A=Box/Flange, B=Pipe-Pipe (default), C=Pin'],
                ['a', 'Initial crack depth (mm)', 'Yes', 'Positive number'],
                ['2c', 'Initial crack length (mm)', 'Yes', 'Positive number'],
                ['p', 'Embedment depth (mm)', 'No', 'Positive number (for EMB/EPL only)'],
                ['Type', 'Crack location', 'No', 'EXT (default), INT, EMB, PLT, EPL'],
                ['Zone', 'Zone classification', 'No', 'A (default), B, C, D, E'],
                ['Life to Frac', 'Output column', 'No', 'Leave empty - filled by analysis'],
            ]
            
            for row_idx, row_data in enumerate(instructions, 1):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws_inst.cell(row=row_idx, column=col_idx, value=value)
                    if row_idx == 1:
                        cell.font = Font(bold=True)
            
            # Column widths for instructions
            ws_inst.column_dimensions['A'].width = 12
            ws_inst.column_dimensions['B'].width = 30
            ws_inst.column_dimensions['C'].width = 10
            ws_inst.column_dimensions['D'].width = 40
            
            # Save
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                wb.save(tmp.name)
                ui.download(tmp.name, 'fatigue_import_template.xlsx')
            
            ui.notify("Template downloaded", type='positive')
            
        except Exception as e:
            logger.error(f"Template download failed: {e}")
            ui.notify(f"Download failed: {e}", type='negative')
    
    # =======================================================================
    # NAVIGATION
    # =======================================================================
    
    def on_go_back(self):
        """Navigate back to fatigue dashboard."""
        ui.navigate.to('/fatigue')
    
    def on_open_session_detail(self, session_id: str):
        """Open session in single analysis mode for detailed editing."""
        ui.navigate.to(f'/fatigue/session/{session_id}')
    
    # =======================================================================
    # UI REFRESH HELPERS
    # =======================================================================
    
    def _refresh_table(self):
        """Refresh sessions table."""
        table = self.state.components.get('sessions_table')
        if table and hasattr(table, 'refresh'):
            table.refresh()
    
    def _refresh_toolbar(self):
        """Refresh toolbar."""
        toolbar = self.state.components.get('toolbar')
        if toolbar and hasattr(toolbar, 'refresh'):
            toolbar.refresh()
    
    def _refresh_settings(self):
        """Refresh settings panel."""
        panel = self.state.components.get('settings_panel')
        if panel and hasattr(panel, 'refresh'):
            panel.refresh()
    
    def _refresh_quick_edit(self):
        """Refresh quick-edit panel."""
        panel = self.state.components.get('quick_edit')
        if panel and hasattr(panel, 'refresh'):
            panel.refresh()
    
    def _refresh_progress(self):
        """Refresh progress panel."""
        panel = self.state.components.get('progress_panel')
        if panel and hasattr(panel, 'update'):
            panel.refresh()
    
    def _refresh_summary(self):
        """Refresh results summary."""
        summary = self.state.components.get('summary')
        if summary and hasattr(summary, 'refresh'):
            summary.refresh()
    
    def _refresh_all(self):
        """Refresh all components."""
        self._refresh_table()
        self._refresh_toolbar()
        self._refresh_settings()
        self._refresh_quick_edit()
        self._refresh_summary()
        self._refresh_progress() 

        # Update phase
        self.state.update_phase()
