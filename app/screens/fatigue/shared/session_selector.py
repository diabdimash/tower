# # app/screens/fatigue/shared/session_selector.py
# """Session selector dialog for fatigue analysis - shared between single and batch modes."""

# from typing import Optional, Callable, List, Dict, Any, TYPE_CHECKING, Literal
# from nicegui import ui
# from datetime import datetime

# if TYPE_CHECKING:
#     from app.app_context import AppContext


# class SessionSelector:
#     """
#     Dialog for selecting or creating fatigue sessions.
    
#     Used by both single and batch modes.
#     """
    
#     def __init__(
#         self,
#         ctx: 'AppContext',
#         mode: Literal['single', 'batch'],
#         on_session_selected: Callable[[str], None],
#         on_new_session: Callable[[str], None],
#     ):
#         self.ctx = ctx
#         self.mode = mode
#         self.on_session_selected = on_session_selected
#         self.on_new_session = on_new_session
        
#         self._dialog: Optional[ui.dialog] = None
#         self._sessions_container: Optional[ui.column] = None
#         self._sessions: List[Dict[str, Any]] = []
    
#     def show(self):
#         """Show the session selector dialog."""
#         self._load_sessions()
#         self._build_dialog()
#         self._dialog.open()
    
#     # def _load_sessions(self):
#     #     """Load existing sessions from database."""
#     #     try:
#     #         all_sessions = self.ctx.fatigue_service.list_sessions()
#     #         # Filter by mode - for now, we don't have a type field, 
#     #         # so we'll show all sessions. You can add filtering later.
#     #         # TODO: Add session_type to fatigue_sessions table
#     #         self._sessions = all_sessions
#     #     except Exception as e:
#     #         print(f"Error loading sessions: {e}")
#     #         self._sessions = []

#     def _load_sessions(self):
#         """Load existing sessions or batches from database."""
#         try:
#             if self.mode == 'batch':
#                 # Load batches for batch mode
#                 self._sessions = self.ctx.fatigue_service.list_batches()
#             else:
#                 # Load sessions for single mode
#                 self._sessions = self.ctx.fatigue_service.list_sessions()
#         except Exception as e:
#             print(f"Error loading sessions: {e}")
#             self._sessions = []
    
#     def _build_dialog(self):
#         """Build the dialog UI."""
#         mode_title = 'Single Analysis' if self.mode == 'single' else 'Batch Analysis'
        
#         with ui.dialog() as self._dialog, ui.card().classes('w-[500px] max-h-[600px]'):
#             # Prevent closing by clicking outside
#             self._dialog.props('persistent')
            
#             # Header
#             with ui.row().classes('w-full items-center mb-4'):
#                 ui.icon('engineering', size='md', color='primary')
#                 ui.label(f'Fatigue {mode_title}').classes('text-xl font-bold flex-grow')
#                 ui.button(icon='close', on_click=lambda: self._go_back()).props('flat round dense')
            
#             # New session section
#             with ui.card().classes('w-full bg-blue-50 mb-4'):
#                 ui.label('Create New Session').classes('font-medium')
#                 with ui.row().classes('w-full items-end gap-2'):
#                     self._name_input = ui.input(
#                         label='Session Name',
#                         placeholder='Enter session name...',
#                         value=f"Fatigue {mode_title} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#                     ).classes('flex-grow')
#                     ui.button(
#                         'Create',
#                         icon='add',
#                         on_click=self._create_new_session,
#                         color='primary'
#                     )
            
#             # Existing sessions section
#             ui.label('Or Open Existing Session').classes('font-medium mb-2')
            
#             if not self._sessions:
#                 with ui.row().classes('w-full justify-center p-4'):
#                     ui.icon('inbox', size='xl', color='grey')
#                 with ui.row().classes('w-full justify-center'):
#                     ui.label('No existing sessions').classes('text-gray-500 italic')
#             else:
#                 with ui.scroll_area().classes('w-full max-h-64 border rounded'):
#                     with ui.column().classes('w-full gap-0') as self._sessions_container:
#                         for session in self._sessions:
#                             self._build_session_row(session)
    
#     def _build_session_row(self, session):
#         """Build a row for an existing session."""
#         # Handle both FatigueSession objects and dicts
#         if hasattr(session, 'id'):
#             session_id = session.id
#             name = session.name or 'Unnamed'
#             created = session.created_at or ''
#             # These fields may not exist on FatigueSession
#             joints = getattr(session, 'total_joints', 0) or 0
#             completed = getattr(session, 'completed_joints', 0) or 0
#         else:
#             session_id = session['id']
#             name = session.get('name', 'Unnamed')
#             created = session.get('created_at', '')
#             joints = session.get('total_joints', 0)
#             completed = session.get('completed_joints', 0)
        
#         with ui.row().classes('w-full items-center p-2 hover:bg-gray-100 border-b cursor-pointer'):
#             # Main content - clickable area
#             with ui.column().classes('flex-grow gap-0').on('click', lambda s=session_id: self._select_session(s)):
#                 ui.label(name).classes('font-medium')
#                 with ui.row().classes('gap-4 text-xs text-gray-500'):
#                     if created:
#                         ui.label(f"Created: {created[:16]}")
#                     if joints > 0:
#                         ui.label(f"Joints: {completed}/{joints}")
            
#             # Delete button - separate from clickable area
#             delete_btn = ui.button(
#                 icon='delete',
#                 on_click=lambda s=session_id, n=name: self._confirm_delete(s, n)
#             ).props('flat round dense color=negative')
    
#     def _go_back(self):
#         """Go back to dashboard."""
#         self._dialog.close()
#         ui.navigate.to('/')
    
#     # def _create_new_session(self):
#     #     """Create a new session."""
#     #     name = self._name_input.value.strip()
#     #     if not name:
#     #         name = f"Fatigue Analysis {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#     #     try:
#     #         session_id = self.ctx.fatigue_service.create_session(name)
#     #         self._dialog.close()
#     #         self.on_new_session(session_id)
#     #         ui.notify(f'Created session: {name}', type='positive')
#     #     except Exception as e:
#     #         ui.notify(f'Failed to create session: {e}', type='negative')

#     def _create_new_session(self):
#         """Create a new session or batch."""
#         name = self._name_input.value.strip()
#         if not name:
#             name = f"Fatigue Analysis {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         try:
#             if self.mode == 'batch':
#                 # Create BATCH for batch mode
#                 entity_id = self.ctx.fatigue_service.create_batch(name)
#             else:
#                 # Create session for single mode
#                 entity_id = self.ctx.fatigue_service.create_session(name)
            
#             self._dialog.close()
#             self.on_new_session(entity_id)
#             ui.notify(f'Created: {name}', type='positive')
#         except Exception as e:
#             ui.notify(f'Failed to create: {e}', type='negative')
    
#     def _select_session(self, session_id: str):
#         """Select an existing session."""
#         self._dialog.close()
#         self.on_session_selected(session_id)
    
#     def _confirm_delete(self, session_id: str, name: str):
#         """Show delete confirmation."""
#         with ui.dialog() as confirm_dialog, ui.card():
#             ui.label(f'Delete session "{name}"?').classes('text-lg')
#             ui.label('This will delete all joints and results. This cannot be undone.').classes('text-gray-500')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=confirm_dialog.close).props('flat')
                
#                 def do_delete():
#                     try:
#                         self.ctx.fatigue_service.delete_session(session_id)
#                         confirm_dialog.close()
#                         ui.notify(f'Deleted: {name}', type='info')
#                         # Refresh the list
#                         self._refresh_sessions_list()
#                     except Exception as e:
#                         ui.notify(f'Failed to delete: {e}', type='negative')
                
#                 ui.button('Delete', on_click=do_delete, color='negative')
        
#         confirm_dialog.open()
    
#     def _refresh_sessions_list(self):
#         """Refresh the sessions list after delete."""
#         self._load_sessions()
#         if self._sessions_container:
#             self._sessions_container.clear()
#             with self._sessions_container:
#                 if not self._sessions:
#                     with ui.row().classes('w-full justify-center p-4'):
#                         ui.label('No existing sessions').classes('text-gray-500 italic')
#                 else:
#                     for session in self._sessions:
#                         self._build_session_row(session)



# app/screens/fatigue/shared/session_selector.py
"""Session selector dialog for fatigue analysis - shared between single and batch modes."""

from typing import Optional, Callable, List, Dict, Any, TYPE_CHECKING, Literal
from nicegui import ui
from datetime import datetime

if TYPE_CHECKING:
    from app.app_context import AppContext


class SessionSelector:
    """
    Dialog for selecting or creating fatigue sessions.
    
    Single mode: Shows all sessions (standalone + from batches)
    Batch mode: Shows only batches
    """
    
    def __init__(
        self,
        ctx: 'AppContext',
        mode: Literal['single', 'batch'],
        on_session_selected: Callable[[str], None],
        on_new_session: Callable[[str], None],
    ):
        self.ctx = ctx
        self.mode = mode
        self.on_session_selected = on_session_selected
        self.on_new_session = on_new_session
        
        self._dialog: Optional[ui.dialog] = None
        self._sessions_container: Optional[ui.column] = None
        self._sessions: List[Dict[str, Any]] = []
        self._name_input = None
    
    def show(self):
        """Show the session selector dialog."""
        self._load_sessions()
        self._build_dialog()
        self._dialog.open()
    
    def _load_sessions(self):
        """Load sessions based on mode."""
        try:
            if self.mode == 'batch':
                # Batch mode: only show batches
                self._sessions = self.ctx.fatigue_service.list_batches()
            else:
                # Single mode: show all sessions (standalone + from batches)
                self._sessions = self.ctx.fatigue_service.list_sessions()
        except Exception as e:
            print(f"Error loading sessions: {e}")
            self._sessions = []
    
    def _build_dialog(self):
        """Build the dialog UI."""
        is_batch = self.mode == 'batch'
        mode_title = 'Batch Analysis' if is_batch else 'Single Analysis'
        mode_icon = 'view_list' if is_batch else 'analytics'
        entity_name = 'Batch' if is_batch else 'Session'
        
        with ui.dialog() as self._dialog, ui.card().classes('w-[560px] max-h-[80vh] p-0 overflow-hidden'):
            self._dialog.props('persistent')
            
            # ===============================================================
            # HEADER
            # ===============================================================
            with ui.row().classes('w-full items-center px-6 py-4 border-b border-gray-100'):
                # Icon with background
                with ui.element('div').classes(
                    f'w-10 h-10 rounded-lg flex items-center justify-center '
                    f'{"bg-blue-50" if is_batch else "bg-orange-50"}'
                ):
                    ui.icon(mode_icon, size='sm').classes(
                        f'{"text-blue-600" if is_batch else "text-orange-600"}'
                    )
                
                with ui.column().classes('flex-grow gap-0 ml-3'):
                    ui.label(f'Fatigue {mode_title}').classes('text-lg font-semibold text-gray-800')
                    ui.label(
                        'Analyze multiple joints together' if is_batch else 'Analyze a single joint'
                    ).classes('text-xs text-gray-500')
                
                ui.button(icon='close', on_click=self._go_back) \
                    .props('flat round dense').classes('text-gray-400 hover:text-gray-600')
            
            # ===============================================================
            # CREATE NEW SECTION
            # ===============================================================
            with ui.column().classes('w-full px-6 py-4 bg-gray-50 border-b border-gray-100 gap-3'):
                ui.label(f'Create New {entity_name}').classes('text-sm font-medium text-gray-700')
                
                with ui.row().classes('w-full items-end gap-3'):
                    self._name_input = ui.input(
                        placeholder=f'Enter {entity_name.lower()} name...',
                        value=self._generate_default_name()
                    ).classes('flex-grow').props('outlined dense')
                    
                    ui.button('Create', icon='add', on_click=self._create_new_session) \
                        .props('color=primary unelevated').classes('px-4')
            
            # ===============================================================
            # EXISTING SESSIONS SECTION
            # ===============================================================
            with ui.column().classes('w-full px-6 pt-4 pb-2 gap-0'):
                with ui.row().classes('w-full items-center justify-between mb-3'):
                    ui.label(f'Recent {entity_name}s').classes('text-sm font-medium text-gray-700')
                    ui.label(f'{len(self._sessions)} found').classes('text-xs text-gray-400')
            
            # Sessions list
            with ui.scroll_area().classes('w-full px-6 pb-4').style('max-height: 360px;'):
                with ui.column().classes('w-full gap-2') as self._sessions_container:
                    if not self._sessions:
                        self._build_empty_state()
                    else:
                        for session in self._sessions:
                            self._build_session_card(session)
    
    def _generate_default_name(self) -> str:
        """Generate default name based on mode."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        if self.mode == 'batch':
            return f"Batch {timestamp}"
        return f"Analysis {timestamp}"
    
    def _build_empty_state(self):
        """Build empty state when no sessions exist."""
        entity_name = 'batches' if self.mode == 'batch' else 'sessions'
        
        with ui.column().classes('w-full items-center py-8 gap-3'):
            with ui.element('div').classes('w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center'):
                ui.icon('inbox', size='lg').classes('text-gray-400')
            ui.label(f'No {entity_name} yet').classes('text-gray-500 font-medium')
            ui.label(f'Create your first {entity_name[:-1]} above').classes('text-xs text-gray-400')
    
    def _build_session_card(self, session):
        """Build a card for an existing session."""
        # Extract session data
        if hasattr(session, 'id'):
            session_id = session.id
            name = session.name or 'Unnamed'
            created = session.created_at
            status = getattr(session, 'status', None)
            joints = getattr(session, 'total_joints', 0) or 0
            completed = getattr(session, 'completed_joints', 0) or 0
            batch_name = getattr(session, 'batch_name', None)
        else:
            session_id = session['id']
            name = session.get('name', 'Unnamed')
            created = session.get('created_at')
            status = session.get('status')
            joints = session.get('total_joints', 0)
            completed = session.get('completed_joints', 0)
            batch_name = session.get('batch_name')
        
        # Format date
        if created:
            if isinstance(created, str):
                date_str = created[:10]
            else:
                date_str = created.strftime('%Y-%m-%d')
        else:
            date_str = ''
        
        # Determine status color
        status_config = self._get_status_config(status, completed, joints)
        
        with ui.card().classes(
            'w-full cursor-pointer hover:shadow-md transition-shadow duration-200'
        ).props('flat bordered').on('click', lambda s=session_id: self._select_session(s)):
            with ui.row().classes('w-full items-center p-3 gap-3'):
                # Status indicator
                with ui.element('div').classes(
                    f'w-2 h-10 rounded-full {status_config["bg"]}'
                ):
                    pass
                
                # Main content
                with ui.column().classes('flex-grow gap-1 min-w-0'):
                    with ui.row().classes('items-center gap-2'):
                        ui.label(name).classes('font-medium text-gray-800 truncate')
                        
                        # Show batch badge if session belongs to a batch (single mode only)
                        if batch_name and self.mode == 'single':
                            with ui.element('span').classes(
                                'text-[10px] px-1.5 py-0.5 rounded bg-blue-50 text-blue-600'
                            ):
                                ui.label(batch_name).classes('truncate').style('max-width: 100px;')
                    
                    with ui.row().classes('items-center gap-3 text-xs text-gray-500'):
                        if date_str:
                            with ui.row().classes('items-center gap-1'):
                                ui.icon('calendar_today', size='xs').classes('text-gray-400')
                                ui.label(date_str)
                        
                        if self.mode == 'batch' and joints > 0:
                            with ui.row().classes('items-center gap-1'):
                                ui.icon('layers', size='xs').classes('text-gray-400')
                                ui.label(f'{completed}/{joints} joints')
                        
                        if status_config['label']:
                            ui.label(f'• {status_config["label"]}').classes(status_config['text'])
                
                # Actions
                with ui.row().classes('items-center gap-1'):
                    ui.button(icon='arrow_forward', on_click=lambda s=session_id: self._select_session(s)) \
                        .props('flat round dense').classes('text-gray-400 hover:text-primary')
                    
                    ui.button(icon='delete_outline', on_click=lambda e, s=session_id, n=name: (e.stop_propagation(), self._confirm_delete(s, n))) \
                        .props('flat round dense').classes('text-gray-400 hover:text-red-500')
    
    def _get_status_config(self, status: Optional[str], completed: int, total: int) -> Dict:
        """Get status display configuration."""
        if status:
            status_lower = status.lower()
            if status_lower == 'complete' or status_lower == 'completed':
                return {'bg': 'bg-green-500', 'text': 'text-green-600', 'label': 'Complete'}
            elif status_lower == 'failed' or status_lower == 'error':
                return {'bg': 'bg-red-500', 'text': 'text-red-600', 'label': 'Failed'}
            elif status_lower == 'running':
                return {'bg': 'bg-blue-500', 'text': 'text-blue-600', 'label': 'Running'}
        
        # Infer from progress
        if total > 0:
            if completed == total:
                return {'bg': 'bg-green-500', 'text': 'text-green-600', 'label': 'Complete'}
            elif completed > 0:
                return {'bg': 'bg-amber-500', 'text': 'text-amber-600', 'label': 'In Progress'}
        
        return {'bg': 'bg-gray-300', 'text': 'text-gray-500', 'label': None}
    
    def _go_back(self):
        """Go back to dashboard."""
        self._dialog.close()
        ui.navigate.to('/')
    
    def _create_new_session(self):
        """Create a new session or batch."""
        name = self._name_input.value.strip() if self._name_input else ''
        if not name:
            name = self._generate_default_name()
        
        try:
            if self.mode == 'batch':
                entity_id = self.ctx.fatigue_service.create_batch(name)
            else:
                entity_id = self.ctx.fatigue_service.create_session(name)
            
            self._dialog.close()
            self.on_new_session(entity_id)
            ui.notify(f'Created: {name}', type='positive')
        except Exception as e:
            ui.notify(f'Failed to create: {e}', type='negative')
    
    def _select_session(self, session_id: str):
        """Select an existing session."""
        self._dialog.close()
        self.on_session_selected(session_id)
    
    def _confirm_delete(self, session_id: str, name: str):
        """Show delete confirmation."""
        entity_name = 'batch' if self.mode == 'batch' else 'session'
        
        with ui.dialog() as confirm_dialog, ui.card().classes('w-80 p-0 overflow-hidden'):
            # Header
            with ui.row().classes('w-full items-center px-4 py-3 bg-red-50'):
                ui.icon('warning', size='sm').classes('text-red-600')
                ui.label(f'Delete {entity_name}?').classes('font-semibold text-red-800 ml-2')
            
            # Content
            with ui.column().classes('px-4 py-4 gap-2'):
                ui.label(f'"{name}"').classes('font-medium text-gray-800')
                ui.label(
                    'This will permanently delete all data. This cannot be undone.'
                ).classes('text-sm text-gray-500')
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2 px-4 py-3 bg-gray-50'):
                ui.button('Cancel', on_click=confirm_dialog.close) \
                    .props('flat').classes('text-gray-600')
                
                def do_delete():
                    try:
                        if self.mode == 'batch':
                            self.ctx.fatigue_service.delete_batch(session_id)
                        else:
                            self.ctx.fatigue_service.delete_session(session_id)
                        confirm_dialog.close()
                        ui.notify(f'Deleted: {name}', type='info')
                        self._refresh_sessions_list()
                    except Exception as e:
                        ui.notify(f'Failed to delete: {e}', type='negative')
                
                ui.button('Delete', on_click=do_delete) \
                    .props('unelevated color=negative')
        
        confirm_dialog.open()
    
    def _refresh_sessions_list(self):
        """Refresh the sessions list after delete."""
        self._load_sessions()
        if self._sessions_container:
            self._sessions_container.clear()
            with self._sessions_container:
                if not self._sessions:
                    self._build_empty_state()
                else:
                    for session in self._sessions:
                        self._build_session_card(session)
    
    # ===========================================================================
    # CLASS METHOD FOR ROUTER INTEGRATION
    # ===========================================================================
    
    @classmethod
    def show_for_route(cls, ctx: 'AppContext', mode: Literal['single', 'batch'] = 'single'):
        """Show selector for router integration."""
        def on_session_selected(session_id: str):
            if mode == 'single':
                ui.navigate.to(f'/fatigue/session/{session_id}')
            else:
                ui.navigate.to(f'/fatigue/batch/{session_id}')
        
        def on_new_session(session_id: str):
            if mode == 'single':
                ui.navigate.to(f'/fatigue/session/{session_id}')
            else:
                ui.navigate.to(f'/fatigue/batch/{session_id}')
        
        with ui.column().classes('w-full h-screen items-center justify-center bg-gray-50'):
            selector = cls(
                ctx=ctx,
                mode=mode,
                on_session_selected=on_session_selected,
                on_new_session=on_new_session,
            )
            selector.show()
