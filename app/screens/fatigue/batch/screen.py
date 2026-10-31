# # app/screens/fatigue/batch/screen.py
# """
# Batch fatigue analysis screen.

# Layout-only file - all logic is in handlers.py.
# """

# from typing import Optional
# from nicegui import ui
# from typing import TYPE_CHECKING
# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueBatchState
# from .handlers import FatigueBatchHandlers
# from .components import (
#     BatchToolbar,
#     SessionConfigPanel,
#     JointsTable,
#     ImportDialog,
#     BulkEditDialog,
#     ProgressPanel,
#     ResultsSummary,
# )


# def fatigue_batch_screen(ctx: 'AppContext', batch_id: str):
#     """
#     Build the batch fatigue analysis screen.
    
#     Args:
#         ctx: Application context  
#         batch_id: Batch session ID (REQUIRED)
#     """
    
#     # Verify session exists
#     session = ctx.fatigue_engine.service.get_session(batch_id)
#     if not session:
#         ui.notify('Session not found', type='negative')
#         ui.navigate.to('/fatigue/batch')
#         return
    
#     # Initialize state
#     state = FatigueBatchState()
#     state.session_id = batch_id
#     state.session_name = session.get('name', 'Batch Analysis')
    
#     # Load config
#     config = ctx.fatigue_engine.service.get_session_config(batch_id)
#     if config:
#         state.config = config
    
#     # Initialize handlers
#     handlers = FatigueBatchHandlers(ctx, state)
    
#     # Load joints into state
#     joints_data = ctx.fatigue_engine.service.get_joints(batch_id)
#     for j in joints_data:
#         from .state import JointRow, JointStatus
#         state.joints.append(JointRow(
#             db_id=j['id'],
#             joint_id=j['joint_name'],
#             weld_type=j['weld_type'],
#             zone=j['zone'],
#             crack_location=j['crack_location'],
#             initial_a=j['initial_a_mm'],
#             initial_2c=j['initial_2c_mm'],
#             embedment=j.get('embedment_p_mm', 0.0),
#             status=JointStatus(j.get('status', 'pending')),
#         ))
    
#     # Build UI
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = BatchToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - config and import
#             with ui.column().classes('w-80 h-full border-r overflow-y-auto'):
#                 # Session config
#                 config_panel = SessionConfigPanel(state, handlers)
#                 state.components['config_panel'] = config_panel
                
#                 ui.separator()
                
#                 # Import section
#                 with ui.expansion('Import Joints', icon='upload', value=True).classes('w-full'):
#                     with ui.column().classes('w-full gap-2 p-2'):
#                         ui.upload(
#                             label='Drop Excel file',
#                             on_upload=handlers.on_upload_file,
#                             auto_upload=True
#                         ).classes('w-full').props('accept=".xlsx,.xls"')
                        
#                         with ui.row().classes('w-full justify-between'):
#                             ui.button('Template', icon='download',
#                                      on_click=handlers.on_download_template).props('flat dense')
#                             ui.button('Add Manual', icon='add',
#                                      on_click=lambda: _show_add_dialog(state, handlers)).props('flat dense')
                
#                 ui.separator()
                
#                 # Progress panel
#                 progress_panel = ProgressPanel(state, handlers)
#                 state.components['progress_panel'] = progress_panel
                
#                 # Stats summary
#                 results_summary = ResultsSummary(state, handlers)
#                 state.components['results_summary'] = results_summary
            
#             # Main area - joints table
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 # Table toolbar
#                 with ui.row().classes('w-full items-center justify-between p-2 border-b'):
#                     ui.label('Joints').classes('text-lg font-bold')
                    
#                     with ui.row().classes('items-center gap-2'):
#                         ui.label(f'{state.total_joints} total').classes('text-sm text-grey')
                        
#                         if state.has_selection:
#                             ui.button('Bulk Edit', icon='edit',
#                                      on_click=lambda: _show_bulk_edit(state, handlers)).props('flat')
                
#                 # Table
#                 joints_table = JointsTable(state, handlers)
#                 state.components['joints_table'] = joints_table
    
#     # Dialogs
#     import_dialog = ImportDialog(state, handlers)
#     state.components['import_dialog'] = import_dialog
    
#     bulk_edit_dialog = BulkEditDialog(state, handlers)
#     state.components['bulk_edit_dialog'] = bulk_edit_dialog
    
#     # Initialize on page load
#     # ui.timer(0.1, init_session, once=True)


# # def _show_add_dialog(state: FatigueBatchState, handlers: FatigueBatchHandlers):
# #     """Show dialog to add joint manually."""
# #     with ui.dialog() as dialog, ui.card().classes('w-80'):
# #         ui.label('Add Joint').classes('text-lg font-bold')
        
# #         joint_id = ui.input('Joint ID', value=f'J{state.total_joints + 1}')
# #         weld_type = ui.select(label='Weld Type', options={'A': 'Box', 'B': 'Pipe-Pipe', 'C': 'Pin'}, value='B')
# #         zone = ui.select('Zone', options={z.value: z.value for z in ['A', 'B', 'C', 'D', 'E']}, value='A')
# #         location = ui.select('Location', options={'EXT': 'External', 'INT': 'Internal'}, value='EXT')
# #         depth = ui.number('Depth a (mm)', value=0.5, format='%.2f')
# #         length = ui.number('Length 2c (mm)', value=2.0, format='%.2f')
        
# #         with ui.row().classes('w-full justify-end gap-2'):
# #             ui.button('Cancel', on_click=dialog.close).props('flat')
            
# #             async def add():
# #                 await handlers.on_add_joint_manual({
# #                     'joint_id': joint_id.value,
# #                     'weld_type': weld_type.value,
# #                     'zone': zone.value,
# #                     'crack_location': location.value,
# #                     'depth_mm': depth.value,
# #                     'half_length_mm': length.value / 2,
# #                 })
# #                 dialog.close()
            
# #             ui.button('Add', on_click=add, color='primary')
    
# #     dialog.open()

# def _show_add_dialog(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#     """Show dialog to manually add a joint."""
#     with ui.dialog() as dialog, ui.card().classes('w-96'):
#         ui.label('Add Joint Manually').classes('text-lg font-bold')
        
#         joint_id = ui.input(label='Joint ID', placeholder='e.g., J001').classes('w-full')
        
#         weld_type = ui.select(
#             label='Weld Type',
#             options={'A': 'Box', 'B': 'Pipe-Pipe', 'C': 'Pin'},
#             value='B'
#         ).classes('w-full')
        
#         zone = ui.select(
#             label='Zone',
#             options={'A': 'Zone A', 'B': 'Zone B', 'C': 'Zone C', 'D': 'Zone D', 'E': 'Zone E'},
#             value='A'
#         ).classes('w-full')
        
#         crack_location = ui.select(
#             label='Crack Location',
#             options={'EXT': 'External', 'INT': 'Internal', 'EMB': 'Embedded'},
#             value='EXT'
#         ).classes('w-full')
        
#         with ui.row().classes('w-full gap-2'):
#             initial_a = ui.number(label='Initial a (mm)', value=0.5, min=0.1, step=0.1).classes('flex-grow')
#             initial_2c = ui.number(label='Initial 2c (mm)', value=2.0, min=0.1, step=0.1).classes('flex-grow')
        
#         embedment = ui.number(label='Embedment p (mm)', value=0.0, min=0.0, step=0.1).classes('w-full')
        
#         with ui.row().classes('w-full justify-end gap-2 mt-4'):
#             ui.button('Cancel', on_click=dialog.close).props('flat')
            
#             async def add_joint():
#                 if not joint_id.value:
#                     ui.notify('Joint ID is required', type='warning')
#                     return
                
#                 joint_data = {
#                     'joint_id': joint_id.value,
#                     'weld_type': weld_type.value,
#                     'zone': zone.value,
#                     'crack_location': crack_location.value,
#                     'initial_a_mm': initial_a.value,
#                     'initial_2c_mm': initial_2c.value,
#                     'embedment_mm': embedment.value,
#                 }
#                 await handlers.on_add_joint_manual(joint_data)
#                 dialog.close()
            
#             ui.button('Add Joint', on_click=add_joint, color='primary')
    
#     dialog.open()


# def _show_bulk_edit(state: FatigueBatchState, handlers: FatigueBatchHandlers):
#     """Show bulk edit dialog."""
#     if 'bulk_edit_dialog' in state.components:
#         state.components['bulk_edit_dialog'].open()




# # app/screens/fatigue/batch/screen.py
# """
# Batch fatigue analysis screen.

# Layout-only file - all logic is in handlers.py.
# """

# import logging
# from typing import Optional
# from nicegui import ui
# from typing import TYPE_CHECKING
# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueBatchState, JointRow, JointStatus
# from .handlers import FatigueBatchHandlers
# from .components import (
#     BatchToolbar,
#     SessionConfigPanel,
#     JointsTable,
#     ImportDialog,
#     BulkEditDialog,
#     ProgressPanel,
#     ResultsSummary,
# )

# logger = logging.getLogger(__name__)


# def fatigue_batch_screen(ctx: 'AppContext', batch_id: str):
#     """
#     Build the batch fatigue analysis screen.
    
#     Args:
#         ctx: Application context  
#         batch_id: Batch session ID (REQUIRED)
#     """
    
#     # Initialize state
#     state = FatigueBatchState()
    
#     # Load full session data using new hydration method
#     session_data = ctx.fatigue_engine.service.load_full_session(batch_id)
    
#     if not session_data:
#         ui.notify('Session not found', type='negative')
#         ui.navigate.to('/fatigue/batch')
#         return
    
#     # Hydrate state from session data
#     state.hydrate_from_session(session_data)
#     logger.info(f"Loaded batch session {batch_id} with {session_data.total_joints} joints")
    
#     # Initialize handlers
#     handlers = FatigueBatchHandlers(ctx, state)
    
#     # Build UI
#     with ui.column().classes('w-full h-screen'):
#         # Toolbar
#         toolbar = BatchToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # Main content
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # Left panel - config and import
#             with ui.column().classes('w-80 h-full border-r overflow-y-auto'):
#                 # Session config
#                 config_panel = SessionConfigPanel(state, handlers)
#                 state.components['config_panel'] = config_panel
                
#                 ui.separator()
                
#                 # Import section
#                 with ui.expansion('Import Joints', icon='upload', value=True).classes('w-full'):
#                     with ui.column().classes('w-full gap-2 p-2'):
#                         ui.upload(
#                             label='Drop Excel file',
#                             on_upload=handlers.on_upload_file,
#                             auto_upload=True
#                         ).classes('w-full').props('accept=".xlsx,.xls"')
                        
#                         with ui.row().classes('w-full justify-between'):
#                             ui.button('Template', icon='download',
#                                      on_click=handlers.on_download_template).props('flat dense')
#                             ui.button('Add Manual', icon='add',
#                                      on_click=lambda: _show_add_dialog(state, handlers)).props('flat dense')
                
#                 ui.separator()
                
#                 # Progress panel
#                 progress_panel = ProgressPanel(state, handlers)
#                 state.components['progress_panel'] = progress_panel
                
#                 # Stats summary
#                 results_summary = ResultsSummary(state, handlers)
#                 state.components['results_summary'] = results_summary
            
#             # Main area - joints table
#             with ui.column().classes('flex-grow h-full overflow-hidden'):
#                 # Table toolbar
#                 with ui.row().classes('w-full items-center justify-between p-2 border-b'):
#                     ui.label('Joints').classes('text-lg font-bold')
                    
#                     with ui.row().classes('items-center gap-2'):
#                         @ui.refreshable
#                         def joint_count_label():
#                             ui.label(f'{state.total_joints} total').classes('text-sm text-grey')
                        
#                         joint_count_label()
#                         state.components['joint_count_label'] = joint_count_label
                        
#                         @ui.refreshable
#                         def bulk_edit_button():
#                             if state.has_selection:
#                                 ui.button('Bulk Edit', icon='edit',
#                                          on_click=lambda: _show_bulk_edit(state, handlers)).props('flat')
                        
#                         bulk_edit_button()
#                         state.components['bulk_edit_button'] = bulk_edit_button
                
#                 # Table
#                 joints_table = JointsTable(state, handlers)
#                 state.components['joints_table'] = joints_table
    
#     # Dialogs
#     import_dialog = ImportDialog(state, handlers)
#     state.components['import_dialog'] = import_dialog
    
#     bulk_edit_dialog = BulkEditDialog(state, handlers)
#     state.components['bulk_edit_dialog'] = bulk_edit_dialog


# def _show_add_dialog(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#     """Show dialog to manually add a joint."""
#     with ui.dialog() as dialog, ui.card().classes('w-96'):
#         ui.label('Add Joint Manually').classes('text-lg font-bold')
        
#         joint_id = ui.input(label='Joint ID', placeholder='e.g., J001').classes('w-full')
        
#         weld_type = ui.select(
#             label='Weld Type',
#             options={'A': 'Box', 'B': 'Pipe-Pipe', 'C': 'Pin'},
#             value='B'
#         ).classes('w-full')
        
#         zone = ui.select(
#             label='Zone',
#             options={'A': 'Zone A', 'B': 'Zone B', 'C': 'Zone C', 'D': 'Zone D', 'E': 'Zone E'},
#             value='A'
#         ).classes('w-full')
        
#         crack_location = ui.select(
#             label='Crack Location',
#             options={'EXT': 'External', 'INT': 'Internal', 'EMB': 'Embedded'},
#             value='EXT'
#         ).classes('w-full')
        
#         with ui.row().classes('w-full gap-2'):
#             initial_a = ui.number(label='Initial a (mm)', value=0.5, min=0.1, step=0.1).classes('flex-grow')
#             initial_2c = ui.number(label='Initial 2c (mm)', value=2.0, min=0.1, step=0.1).classes('flex-grow')
        
#         embedment = ui.number(label='Embedment p (mm)', value=0.0, min=0.0, step=0.1).classes('w-full')
        
#         with ui.row().classes('w-full justify-end gap-2 mt-4'):
#             ui.button('Cancel', on_click=dialog.close).props('flat')
            
#             async def add_joint():
#                 if not joint_id.value:
#                     ui.notify('Joint ID is required', type='warning')
#                     return
                
#                 joint_data = {
#                     'joint_id': joint_id.value,
#                     'weld_type': weld_type.value,
#                     'zone': zone.value,
#                     'crack_location': crack_location.value,
#                     'initial_a_mm': initial_a.value,
#                     'initial_2c_mm': initial_2c.value,
#                     'embedment_mm': embedment.value,
#                 }
#                 await handlers.on_add_joint_manual(joint_data)
#                 dialog.close()
            
#             ui.button('Add Joint', on_click=add_joint, color='primary')
    
#     dialog.open()


# def _show_bulk_edit(state: FatigueBatchState, handlers: FatigueBatchHandlers):
#     """Show bulk edit dialog."""
#     if 'bulk_edit_dialog' in state.components:
#         state.components['bulk_edit_dialog'].open()













# # app/screens/fatigue/batch/screen.py
# """
# Batch fatigue analysis screen.

# Layout-only file - all logic is in handlers.py.
# Uses SessionWithAnalysis directly from FatigueService.
# """

# import logging
# from typing import TYPE_CHECKING

# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueBatchState
# from .handlers import FatigueBatchHandlers
# from .components import (
#     BatchToolbar,
#     SettingsPanel,
#     SessionsTable,
#     QuickEditPanel,
#     ProgressPanel,
#     ResultsSummary,
# )

# logger = logging.getLogger(__name__)


# def fatigue_batch_screen(ctx: 'AppContext', batch_id: str):
#     """
#     Build the batch fatigue analysis screen.
    
#     Args:
#         ctx: Application context  
#         batch_id: Batch ID (REQUIRED - must exist)
#     """
    
#     # =======================================================================
#     # DEBUG - Check database state
#     # =======================================================================
#     print(f"DEBUG: batch_id from URL = '{batch_id}'")
#     print(f"DEBUG: batch_id type = {type(batch_id)}")
    
#     with ctx.fatigue_service._db.get_connection() as conn:
#         # List ALL batches
#         cursor = conn.execute("SELECT id, name, created_at FROM fatigue_batch_sessions ORDER BY created_at DESC")
#         all_batches = cursor.fetchall()
#         print(f"DEBUG: Total batches in DB: {len(all_batches)}")
#         for b in all_batches:
#             print(f"  - id='{b['id']}', name='{b['name']}', match={b['id'] == batch_id}")
        
#         # Direct lookup
#         cursor = conn.execute("SELECT * FROM fatigue_batch_sessions WHERE id = ?", (batch_id,))
#         row = cursor.fetchone()
#         print(f"DEBUG: Direct query for '{batch_id}': {'FOUND' if row else 'NOT FOUND'}")

#     # Initialize state
#     state = FatigueBatchState()
    
#     # Initialize handlers
#     handlers = FatigueBatchHandlers(ctx, state)
    
#     # Load batch data
#     if not handlers.load_batch(batch_id):
#         # load_batch shows error and navigates away
#         print("Batch load failed, navigating away")
#         return
    
#     # =======================================================================
#     # MAIN LAYOUT
#     # =======================================================================
    
#     with ui.column().classes('w-full h-screen bg-gray-50'):
        
#         # ===================================================================
#         # TOOLBAR
#         # ===================================================================
#         toolbar = BatchToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # ===================================================================
#         # MAIN CONTENT
#         # ===================================================================
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # ===============================================================
#             # LEFT PANEL - Settings, Import, Progress, Summary
#             # ===============================================================
#             with ui.scroll_area().classes('h-full border-r bg-white').style('width: 320px; flex-shrink: 0'):
#                 with ui.column().classes('w-full p-3 gap-3'):
                    
#                     # Settings panel (shared defaults + presets)
#                     settings_panel = SettingsPanel(state, handlers)
#                     state.components['settings_panel'] = settings_panel
                    
#                     ui.separator()
                    
#                     # Import section
#                     _build_import_section(state, handlers)
                    
#                     ui.separator()
                    
#                     # Progress panel (shown during run)
#                     progress_panel = ProgressPanel(state, handlers)
#                     state.components['progress_panel'] = progress_panel
                    
#                     # Results summary
#                     summary = ResultsSummary(state, handlers)
#                     state.components['summary'] = summary
            
#             # ===============================================================
#             # CENTER - Sessions Table
#             # ===============================================================
#             with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
#                 sessions_table = SessionsTable(state, handlers)
#                 state.components['sessions_table'] = sessions_table
            
#             # ===============================================================
#             # RIGHT PANEL - Quick Edit (for focused session)
#             # ===============================================================
#             with ui.scroll_area().classes('h-full border-l bg-white').style('width: 300px; flex-shrink: 0'):
#                 with ui.column().classes('w-full p-3'):
#                     quick_edit = QuickEditPanel(state, handlers)
#                     state.components['quick_edit'] = quick_edit


# def _build_import_section(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#     """Build the import section."""
#     with ui.expansion('Import Sessions', icon='upload_file', value=True).classes('w-full'):
#         with ui.column().classes('w-full gap-3 p-2'):
            
#             # File upload
#             upload = ui.upload(
#                 label='Drop Excel file here',
#                 on_upload=handlers.on_upload_file,
#                 auto_upload=True
#             ).classes('w-full').props('accept=".xlsx,.xls" flat bordered')
            
#             # Action buttons
#             with ui.row().classes('w-full justify-between'):
#                 ui.button('Template', icon='download',
#                          on_click=handlers.on_download_template
#                 ).props('flat dense color=grey')
                
#                 ui.button('Add Manual', icon='add',
#                          on_click=lambda: _show_add_dialog(state, handlers)
#                 ).props('flat dense color=primary')


# def _show_add_dialog(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#     """Show dialog to manually add a session."""
#     with ui.dialog() as dialog, ui.card().classes('w-96'):
#         ui.label('Add Session').classes('text-lg font-bold mb-2')
        
#         # Form fields
#         name_input = ui.input(
#             label='Session Name / Joint ID',
#             placeholder='e.g., J-001'
#         ).classes('w-full')
        
#         with ui.row().classes('w-full gap-2'):
#             weld_type = ui.select(
#                 label='Weld Type',
#                 options={'B': 'Pipe-Pipe (B)', 'A': 'Box End (A)', 'C': 'Pin End (C)'},
#                 value='B'
#             ).classes('flex-grow')
            
#             zone = ui.select(
#                 label='Zone',
#                 options={'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E'},
#                 value='A'
#             ).classes('w-20')
        
#         crack_location = ui.select(
#             label='Crack Location',
#             options={
#                 'EXT': 'External',
#                 'INT': 'Internal',
#                 'EMB': 'Embedded',
#                 'PLT': 'Plate',
#                 'EPL': 'Embedded Plate'
#             },
#             value='EXT'
#         ).classes('w-full')
        
#         with ui.row().classes('w-full gap-2'):
#             initial_a = ui.number(
#                 label='Initial a (mm)',
#                 value=0.5,
#                 min=0.1,
#                 step=0.1,
#                 format='%.2f'
#             ).classes('flex-grow')
            
#             initial_2c = ui.number(
#                 label='Initial 2c (mm)',
#                 value=2.0,
#                 min=0.1,
#                 step=0.1,
#                 format='%.2f'
#             ).classes('flex-grow')
        
#         # Embedment (only for embedded cracks)
#         embedment_row = ui.row().classes('w-full')
#         embedment_row.set_visibility(False)
#         with embedment_row:
#             embedment = ui.number(
#                 label='Embedment p (mm)',
#                 value=0.0,
#                 min=0.0,
#                 step=0.1,
#                 format='%.2f'
#             ).classes('w-full')
        
#         # Show/hide embedment based on location
#         def on_location_change(e):
#             embedment_row.set_visibility(e.value in ('EMB', 'EPL'))
#         crack_location.on('update:model-value', on_location_change)
        
#         ui.separator()
        
#         # Actions
#         with ui.row().classes('w-full justify-end gap-2'):
#             ui.button('Cancel', on_click=dialog.close).props('flat')
            
#             async def add_session():
#                 if not name_input.value:
#                     ui.notify('Name is required', type='warning')
#                     return
                
#                 data = {
#                     'weld_type': weld_type.value,
#                     'zone': zone.value,
#                     'crack_location': crack_location.value,
#                     'initial_a_mm': initial_a.value,
#                     'initial_2c_mm': initial_2c.value,
#                     'embedment_p_mm': embedment.value if crack_location.value in ('EMB', 'EPL') else 0,
#                 }
                
#                 await handlers.on_add_session_manual(name_input.value, data)
#                 dialog.close()
            
#             ui.button('Add', on_click=add_session, color='primary')
    
#     dialog.open()







# # app/screens/fatigue/batch/screen.py
# """
# Batch fatigue analysis screen.

# Layout-only file - all logic is in handlers.py.
# Uses SessionWithAnalysis directly from FatigueService.
# """

# import logging
# from typing import TYPE_CHECKING

# from nicegui import ui

# if TYPE_CHECKING:
#     from app.app_context import AppContext

# from .state import FatigueBatchState
# from .handlers import FatigueBatchHandlers
# from .components import (
#     BatchToolbar,
#     SettingsPanel,
#     SessionsTable,
#     QuickEditPanel,
#     ProgressPanel,
#     ResultsSummary,
# )

# logger = logging.getLogger(__name__)


# def fatigue_batch_screen(ctx: 'AppContext', batch_id: str):
#     """
#     Build the batch fatigue analysis screen.
    
#     Args:
#         ctx: Application context  
#         batch_id: Batch ID (REQUIRED - must exist)
#     """
    
#     # Initialize state
#     state = FatigueBatchState()
    
#     # Initialize handlers
#     handlers = FatigueBatchHandlers(ctx, state)
    
#     # Load batch data
#     if not handlers.load_batch(batch_id):
#         # load_batch shows error and navigates away
#         return
    
#     # =======================================================================
#     # MAIN LAYOUT
#     # =======================================================================
    
#     with ui.column().classes('w-full h-screen bg-gray-50'):
        
#         # ===================================================================
#         # TOOLBAR
#         # ===================================================================
#         toolbar = BatchToolbar(state, handlers)
#         state.components['toolbar'] = toolbar
        
#         # ===================================================================
#         # MAIN CONTENT
#         # ===================================================================
#         with ui.row().classes('w-full flex-grow gap-0 overflow-hidden'):
            
#             # ===============================================================
#             # LEFT PANEL - Settings, Import, Progress, Summary
#             # ===============================================================
#             with ui.scroll_area().classes('h-full border-r bg-white').style('width: 320px; flex-shrink: 0'):
#                 with ui.column().classes('w-full p-3 gap-3'):
                    
#                     # Results summary
#                     summary = ResultsSummary(state, handlers)
#                     state.components['summary'] = summary

#                     ui.separator()
                    
#                     # Progress panel (shown during run)
#                     progress_panel = ProgressPanel(state, handlers)
#                     state.components['progress_panel'] = progress_panel

#                     # Settings panel (shared defaults + presets)
#                     settings_panel = SettingsPanel(state, handlers)
#                     state.components['settings_panel'] = settings_panel
                    
#                     ui.separator()
                    
#                     # Import section
#                     _build_import_section(state, handlers)
                    
                    
            
#             # ===============================================================
#             # CENTER - Sessions Table
#             # ===============================================================
#             with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
#                 sessions_table = SessionsTable(state, handlers)
#                 state.components['sessions_table'] = sessions_table
            
#             # ===============================================================
#             # RIGHT PANEL - Quick Edit (for focused session)
#             # ===============================================================
#             with ui.scroll_area().classes('h-full border-l bg-white').style('width: 300px; flex-shrink: 0'):
#                 with ui.column().classes('w-full p-3'):
#                     quick_edit = QuickEditPanel(state, handlers)
#                     state.components['quick_edit'] = quick_edit


# def _build_import_section(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#     """Build the import section."""
#     with ui.expansion('Import from Excel', icon='upload_file', value=True).classes('w-full'):
#         with ui.column().classes('w-full gap-3 p-2'):
            
#             # File upload
#             upload = ui.upload(
#                 label='Drop Excel file here',
#                 on_upload=handlers.on_upload_file,
#                 auto_upload=True
#             ).classes('w-full').props('accept=".xlsx,.xls" flat bordered')
            
#             # Template download
#             ui.button('Download Template', icon='download',
#                      on_click=handlers.on_download_template
#             ).props('flat dense color=grey').classes('w-full')
            
#             # Help text
#             ui.label(
#                 'Columns: Joint, Weld, a(mm), 2c(mm), Location, Zone'
#             ).classes('text-xs text-gray-400')





# app/screens/fatigue/batch/screen.py
"""
Batch fatigue analysis screen.

Layout-only file - all logic is in handlers.py.
Uses SessionWithAnalysis directly from FatigueService.
"""

import logging
from typing import TYPE_CHECKING

from nicegui import ui

if TYPE_CHECKING:
    from app.app_context import AppContext

from .state import FatigueBatchState
from .handlers import FatigueBatchHandlers
from .components import (
    BatchToolbar,
    SettingsPanel,
    SessionsTable,
    QuickEditPanel,
    ProgressPanel,
    ResultsSummary,
)

logger = logging.getLogger(__name__)



def fatigue_batch_screen(ctx: 'AppContext', batch_id: str):
    """
    Build the batch fatigue analysis screen.
    """
    
    # Initialize state
    state = FatigueBatchState()
    
    # Initialize handlers
    handlers = FatigueBatchHandlers(ctx, state)
    
    # Load batch data
    if not handlers.load_batch(batch_id):
        return
    
    # =======================================================================
    # CSS to hide scrollbars but keep scrolling
    # =======================================================================
    ui.add_head_html('''
    <script>
        console.log('Viewport width:', window.innerWidth);
        document.title = 'Width: ' + window.innerWidth;
    </script>
    ''')
    ui.add_head_html('''
    <style>
    .panel-container {
        overflow-y: auto !important;
        overflow-x: hidden !important;
        scrollbar-width: none; /* Firefox */
        -ms-overflow-style: none; /* IE/Edge */
    }
    .panel-container::-webkit-scrollbar {
        display: none; /* Chrome/Safari/Opera */
    }
                     
    /* =======================================================================
    RESPONSIVE LAYOUT
    ======================================================================= */

    /* Default: 2560x1440 (your current optimized values) */
    .main-container {
        max-width: 2200px;
        padding-left: max(80px, calc(250px - 7vw));
        padding-right: max(80px, calc(250px - 7vw));
    }
    .side-panel {
        width: min(320px, 14.5vw);
        flex-shrink: 0;
    }
    .left-panel {
        padding-right: 16px;
    }
    .right-panel {
        padding-left: 16px;
    }

    /* 1920x1080 and smaller */
    @media (max-width: 2000px) {
        .main-container {
            max-width: 100%;
            padding-left: 80px;
            padding-right: 80px;
        }
        .side-panel {
            width: 280px;
        }
    }

    /* 1920x1080 at 125% scaling (1536px) or smaller laptops */
    @media (max-width: 1600px) {
        .main-container {
            padding-left: 60px;
            padding-right: 60px;
        }
        .side-panel {
            width: 260px;
        }
                     
        .q-table th, .q-table td {
            padding: 4px 6px !important;
            font-size: 0.8rem !important;
        }
        
        /* Smaller header text */
        .q-table thead th {
            font-size: 0.75rem !important;
        }
        
        
        
        /* Compact badges */
        .q-badge {
            font-size: 0.65rem !important;
            padding: 2px 4px !important;
        }
        
        /* Smaller action buttons */
        .q-table td .q-btn {
            padding: 2px !important;
            min-width: 24px !important;
            min-height: 24px !important;
        }
    }

    /* Very small screens */
    @media (max-width: 1400px) {
        .main-container {
            padding-left: 24px;
            padding-right: 24px;
        }
        .side-panel {
            width: 240px;
        }
    }
    </style>
    ''')    
    
    # =======================================================================
    # MAIN LAYOUT
    # At 2560: padding = 80px, panel = 320px
    # At 1920: padding = ~116px, panel = ~278px
    # =======================================================================
    
    with ui.column().classes('w-full h-screen bg-white mx-auto main-container'):
    # with ui.column().classes('w-full h-screen bg-white mx-auto').style(
    #     'max-width: 2200px; '
    #     'padding-left: max(80px, calc(250px - 7vw)); '
    #     'padding-right: max(80px, calc(250px - 7vw));'
    # ):
        
        # ===================================================================
        # TOOLBAR
        # ===================================================================
        with ui.element('div').classes('w-full pt-4 mb-4'):
            toolbar = BatchToolbar(state, handlers)
            state.components['toolbar'] = toolbar
        
        # ===================================================================
        # MAIN CONTENT
        # ===================================================================
        with ui.row().classes('w-full flex-grow overflow-hidden gap-0'):
            
            # ===============================================================
            # LEFT PANEL
            # ===============================================================
            with ui.column().classes('h-full border-r panel-container side-panel left-panel'):
            # with ui.column().classes('h-full border-r panel-container').style(
            #     'width: min(320px, 14.5vw); flex-shrink: 0; padding-right: 16px;'
            # ):
                with ui.column().classes('w-full pb-3 gap-3'):
                    
                    summary = ResultsSummary(state, handlers)
                    state.components['summary'] = summary

                    progress_panel = ProgressPanel(state, handlers)
                    state.components['progress_panel'] = progress_panel

                    settings_panel = SettingsPanel(state, handlers)
                    state.components['settings_panel'] = settings_panel
                    
                    ui.separator()
                    
                    _build_import_section(state, handlers)
            
            # ===============================================================
            # CENTER - Sessions Table
            # ===============================================================
            # with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
            with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
                sessions_table = SessionsTable(state, handlers)
                state.components['sessions_table'] = sessions_table
            
            # ===============================================================
            # RIGHT PANEL
            # ===============================================================
            # with ui.column().classes('h-full border-l panel-container').style(
            #     'width: min(320px, 14.5vw); flex-shrink: 0; padding-left: 16px;'
            # ):
            with ui.column().classes('h-full border-l panel-container side-panel right-panel'):
                with ui.column().classes('w-full pb-3 gap-3'):
                    quick_edit = QuickEditPanel(state, handlers)
                    state.components['quick_edit'] = quick_edit


def _build_import_section(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
    """Build the import section."""
    with ui.expansion('Import from Excel', icon='upload_file', value=False).classes('w-full'):
        with ui.column().classes('w-full gap-3 p-2'):
            
            # File upload
            upload = ui.upload(
                label='Drop Excel file here',
                on_upload=handlers.on_upload_file,
                auto_upload=True
            ).classes('w-full').props('accept=".xlsx,.xls" flat bordered')
            
            # Template download
            ui.button('Download Template', icon='download',
                     on_click=handlers.on_download_template
            ).props('flat dense color=grey').classes('w-full')
            
            # Help text
            ui.label(
                'Columns: Joint, Weld, a(mm), 2c(mm), Location, Zone'
            ).classes('text-xs text-gray-400')

def _build_import_section(state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
    """Build the import section."""
    with ui.expansion('Import from Excel', icon='upload_file', value=False).classes('w-full'):
        with ui.column().classes('w-full gap-3 p-2'):
            
            # File upload
            upload = ui.upload(
                label='Drop Excel file here',
                on_upload=handlers.on_upload_file,
                auto_upload=True
            ).classes('w-full').props('accept=".xlsx,.xls" flat bordered')
            
            # Template download
            ui.button('Download Template', icon='download',
                     on_click=handlers.on_download_template
            ).props('flat dense color=grey').classes('w-full')
            
            # Help text
            ui.label(
                'Columns: Joint, Weld, a(mm), 2c(mm), Location, Zone'
            ).classes('text-xs text-gray-400')
