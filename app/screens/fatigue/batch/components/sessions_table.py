# # app/screens/fatigue/batch/components/sessions_table.py
# """Sessions table for batch screen."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class SessionsTable:
#     """
#     Interactive sessions table with selection, sorting, filtering.
    
#     Each row represents a FatigueSession (what used to be called "joint").
#     """
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._table = None
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full h-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
        
#         with self._container:
#             # ===============================================================
#             # TABLE TOOLBAR
#             # ===============================================================
#             with ui.row().classes('w-full items-center justify-between px-3 py-2 bg-gray-100 border-b'):
#                 # Left - title and count
#                 with ui.row().classes('items-center gap-2'):
#                     ui.label('Sessions').classes('font-bold')
#                     ui.badge(f'{self.state.total_count}').props('outline color=grey')
                
#                 # Center - search
#                 with ui.row().classes('items-center gap-2'):
#                     ui.input(
#                         placeholder='Search...',
#                         value=self.state.search_query
#                     ).classes('w-48').props('dense clearable').on(
#                         'update:model-value',
#                         lambda e: self.handlers.on_search_change(e.args if e.args else '')
#                     )
                
#                 # Right - filter and bulk actions
#                 with ui.row().classes('items-center gap-2'):
#                     # Status filter
#                     ui.select(
#                         options={
#                             None: 'All',
#                             'pending': 'Pending',
#                             'complete': 'Complete',
#                             'stale': 'Needs Recalc'
#                         },
#                         value=self.state.filter_status,
#                         on_change=lambda e: self.handlers.on_filter_change(e.value)
#                     ).props('dense borderless').classes('w-32')
            
#             # ===============================================================
#             # TABLE CONTENT
#             # ===============================================================
#             with ui.scroll_area().classes('w-full flex-grow'):
#                 self._build_table_content()
    
#     def _build_table_content(self):
#         """Build the actual table."""
#         sessions = self.state.get_filtered_sessions()
        
#         if not sessions:
#             # Empty state
#             with ui.column().classes('w-full items-center justify-center py-16'):
#                 ui.icon('inbox', size='4rem', color='grey')
#                 if self.state.total_count == 0:
#                     ui.label('No sessions yet').classes('text-lg text-gray-400')
#                     ui.label('Import from Excel or add manually').classes('text-sm text-gray-400')
#                 else:
#                     ui.label('No sessions match filter').classes('text-lg text-gray-400')
#             return
        
#         # Build rows data
#         rows = []
#         for item in sessions:
#             s = item.session
#             a = item.analysis
            
#             # Determine status
#             if a is None:
#                 status = 'pending'
#                 status_label = 'Pending'
#                 status_color = 'grey'
#             elif item.needs_recalc:
#                 status = 'stale'
#                 status_label = 'Stale'
#                 status_color = 'orange'
#             else:
#                 status = 'complete'
#                 status_label = 'Complete'
#                 status_color = 'green'
            
#             rows.append({
#                 'id': s.id,
#                 'name': s.name,
#                 'weld_type': s.weld_type,
#                 'zone': s.zone,
#                 'location': s.crack_location,
#                 'initial_a': s.initial_a_mm,
#                 'initial_2c': s.initial_2c_mm,
#                 'life': a.remaining_life_years if a else None,
#                 'failure_mode': a.failure_mode if a else None,
#                 'status': status,
#                 'status_label': status_label,
#                 'status_color': status_color,
#                 'selected': s.id in self.state.selected_session_ids,
#             })
        
#         # Define columns
#         columns = [
#             {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'style': 'width: 40px'},
#             {'name': 'name', 'label': 'Name', 'field': 'name', 'sortable': True, 'align': 'left'},
#             {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'sortable': True, 'align': 'center'},
#             {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'sortable': True, 'align': 'center'},
#             {'name': 'location', 'label': 'Location', 'field': 'location', 'align': 'center'},
#             {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'right'},
#             {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'right'},
#             {'name': 'status', 'label': 'Status', 'field': 'status_label', 'sortable': True, 'align': 'center'},
#             {'name': 'life', 'label': 'Life (yrs)', 'field': 'life', 'sortable': True, 'align': 'right'},
#             {'name': 'actions', 'label': '', 'field': 'actions', 'align': 'center', 'style': 'width: 100px'},
#         ]
        
#         # Create table
#         self._table = ui.table(
#             columns=columns,
#             rows=rows,
#             row_key='id',
#             pagination={'rowsPerPage': 50, 'sortBy': self.state.sort_column}
#         ).classes('w-full')
        
#         # Custom slots
        
#         # Selection checkbox
#         self._table.add_slot('header-cell-select', '''
#             <q-th :props="props" auto-width>
#                 <q-checkbox
#                     :model-value="''' + ('true' if self.state.all_selected else 'false') + '''"
#                     @update:model-value="val => $parent.$emit('select-all', val)"
#                 />
#             </q-th>
#         ''')
        
#         self._table.add_slot('body-cell-select', '''
#             <q-td :props="props" auto-width>
#                 <q-checkbox
#                     :model-value="props.row.selected"
#                     @update:model-value="val => $parent.$emit('toggle-select', props.row)"
#                 />
#             </q-td>
#         ''')
        
#         # Status badge
#         self._table.add_slot('body-cell-status', '''
#             <q-td :props="props">
#                 <q-badge 
#                     :color="props.row.status_color"
#                     :label="props.row.status_label"
#                     outline
#                 />
#             </q-td>
#         ''')
        
#         # Life value with formatting
#         self._table.add_slot('body-cell-life', '''
#             <q-td :props="props">
#                 <span v-if="props.row.life !== null" 
#                       :class="props.row.life < 10 ? 'text-red-600 font-bold' : 
#                               props.row.life < 25 ? 'text-orange-600' : ''">
#                     {{ props.row.life.toFixed(1) }}
#                 </span>
#                 <span v-else class="text-gray-400">-</span>
#             </q-td>
#         ''')
        
#         # Actions
#         self._table.add_slot('body-cell-actions', '''
#             <q-td :props="props">
#                 <q-btn flat round dense icon="play_arrow" size="sm" color="primary"
#                        @click.stop="$parent.$emit('run-single', props.row)">
#                     <q-tooltip>Run</q-tooltip>
#                 </q-btn>
#                 <q-btn flat round dense icon="open_in_new" size="sm"
#                        @click.stop="$parent.$emit('open-detail', props.row)">
#                     <q-tooltip>Open Details</q-tooltip>
#                 </q-btn>
#                 <q-btn flat round dense icon="delete" size="sm" color="negative"
#                        @click.stop="$parent.$emit('delete', props.row)">
#                     <q-tooltip>Delete</q-tooltip>
#                 </q-btn>
#             </q-td>
#         ''')
        
#         # Event handlers
#         self._table.on('select-all', lambda e: self.handlers.on_select_all(e.args))
#         self._table.on('toggle-select', lambda e: self._on_toggle_select(e.args))
#         self._table.on('run-single', lambda e: self._on_run_single(e.args))
#         self._table.on('open-detail', lambda e: self._on_open_detail(e.args))
#         self._table.on('delete', lambda e: self._on_delete(e.args))
        
#         # Row click for focus
#         self._table.on('row-click', lambda e: self._on_row_click(e.args))
    
#     def _on_toggle_select(self, row_data):
#         """Handle selection toggle."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             self.handlers.on_toggle_selection(session_id)
    
#     def _on_run_single(self, row_data):
#         """Handle run single session."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             import asyncio
#             asyncio.create_task(self.handlers.on_run_single(session_id))
    
#     def _on_open_detail(self, row_data):
#         """Handle open in detail view."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             self.handlers.on_open_session_detail(session_id)
    
#     def _on_delete(self, row_data):
#         """Handle delete with confirmation."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#             name = row_data.get('name', 'Session')
#         else:
#             session_id = row_data
#             name = 'Session'
        
#         if not session_id:
#             return
        
#         with ui.dialog() as dialog, ui.card().classes('w-72'):
#             ui.label('Delete Session?').classes('text-lg font-bold')
#             ui.label(f'Delete "{name}"? This cannot be undone.').classes('text-gray-600')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def confirm():
#                     await self.handlers.on_delete_session(session_id)
#                     dialog.close()
                
#                 ui.button('Delete', on_click=confirm, color='negative')
        
#         dialog.open()
    
#     def _on_row_click(self, event_args):
#         """Handle row click to focus session."""
#         # event_args is (event, row, index)
#         if isinstance(event_args, (list, tuple)) and len(event_args) >= 2:
#             row = event_args[1]
#             if isinstance(row, dict):
#                 session_id = row.get('id')
#                 if session_id:
#                     self.handlers.on_focus_session(session_id)
    
#     def refresh(self):
#         """Refresh table."""
#         self._rebuild()





# # app/screens/fatigue/batch/components/sessions_table.py
# """Sessions table for batch screen."""

# from nicegui import ui
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers


# class SessionsTable:
#     """
#     Interactive sessions table with selection, sorting, filtering.
    
#     Each row represents a FatigueSession (what used to be called "joint").
#     """
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._container = None
#         self._table = None
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full h-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
        
#         with self._container:
#             # ===============================================================
#             # TABLE TOOLBAR
#             # ===============================================================
#             with ui.row().classes('w-full items-center justify-between px-3 py-2 bg-gray-100 border-b'):
#                 # Left - title and count
#                 with ui.row().classes('items-center gap-2'):
#                     ui.label('Sessions').classes('font-bold')
#                     ui.badge(f'{self.state.total_count}').props('outline color=grey')
                
#                 # Center - search
#                 with ui.row().classes('items-center gap-2'):
#                     ui.input(
#                         placeholder='Search...',
#                         value=self.state.search_query
#                     ).classes('w-48').props('dense clearable').on(
#                         'update:model-value',
#                         lambda e: self.handlers.on_search_change(e.args if e.args else '')
#                     )
                
#                 # Right - filter and bulk actions
#                 with ui.row().classes('items-center gap-2'):
#                     # Status filter
#                     ui.select(
#                         options={
#                             None: 'All',
#                             'pending': 'Pending',
#                             'complete': 'Complete',
#                             'stale': 'Needs Recalc'
#                         },
#                         value=self.state.filter_status,
#                         on_change=lambda e: self.handlers.on_filter_change(e.value)
#                     ).props('dense borderless').classes('w-32')
            
#             # ===============================================================
#             # TABLE CONTENT
#             # ===============================================================
#             with ui.scroll_area().classes('w-full flex-grow'):
#                 self._build_table_content()
    
#     def _build_table_content(self):
#         """Build the actual table."""
#         sessions = self.state.get_filtered_sessions()
        
#         if not sessions:
#             # Empty state
#             with ui.column().classes('w-full items-center justify-center py-16'):
#                 ui.icon('inbox', size='4rem', color='grey')
#                 if self.state.total_count == 0:
#                     ui.label('No sessions yet').classes('text-lg text-gray-400')
#                     ui.label('Import from Excel or add manually').classes('text-sm text-gray-400')
#                 else:
#                     ui.label('No sessions match filter').classes('text-lg text-gray-400')
#             return
        
#         # Build rows data
#         rows = []
#         for item in sessions:
#             s = item.session
#             a = item.analysis
            
#             # Determine status
#             if a is None:
#                 status = 'pending'
#                 status_label = 'Pending'
#                 status_color = 'grey'
#             elif item.needs_recalc:
#                 status = 'stale'
#                 status_label = 'Stale'
#                 status_color = 'orange'
#             else:
#                 status = 'complete'
#                 status_label = 'Complete'
#                 status_color = 'green'
            
#             rows.append({
#                 'id': s.id,
#                 'name': s.name,
#                 'weld_type': s.weld_type,
#                 'zone': s.zone,
#                 'location': s.crack_location,
#                 'initial_a': s.initial_a_mm,
#                 'initial_2c': s.initial_2c_mm,
#                 'life': a.remaining_life_years if a else None,
#                 'failure_mode': a.failure_mode if a else None,
#                 'status': status,
#                 'status_label': status_label,
#                 'status_color': status_color,
#                 'selected': s.id in self.state.selected_session_ids,
#             })
        
#         # Define columns
#         columns = [
#             {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'style': 'width: 40px'},
#             {'name': 'name', 'label': 'Name', 'field': 'name', 'sortable': True, 'align': 'left'},
#             {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'sortable': True, 'align': 'center'},
#             {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'sortable': True, 'align': 'center'},
#             {'name': 'location', 'label': 'Location', 'field': 'location', 'align': 'center'},
#             {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'right'},
#             {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'right'},
#             {'name': 'status', 'label': 'Status', 'field': 'status_label', 'sortable': True, 'align': 'center'},
#             {'name': 'life', 'label': 'Life (yrs)', 'field': 'life', 'sortable': True, 'align': 'right'},
#             {'name': 'actions', 'label': '', 'field': 'actions', 'align': 'center', 'style': 'width: 100px'},
#         ]
        
#         # Create table
#         self._table = ui.table(
#             columns=columns,
#             rows=rows,
#             row_key='id',
#             pagination={'rowsPerPage': 50, 'sortBy': self.state.sort_column}
#         ).classes('w-full')
        
#         # Custom slots
        
#         # Selection checkbox
#         self._table.add_slot('header-cell-select', '''
#             <q-th :props="props" auto-width>
#                 <q-checkbox
#                     :model-value="''' + ('true' if self.state.all_selected else 'false') + '''"
#                     @update:model-value="val => $parent.$emit('select-all', val)"
#                 />
#             </q-th>
#         ''')
        
#         self._table.add_slot('body-cell-select', '''
#             <q-td :props="props" auto-width>
#                 <q-checkbox
#                     :model-value="props.row.selected"
#                     @update:model-value="val => $parent.$emit('toggle-select', props.row)"
#                 />
#             </q-td>
#         ''')
        
#         # Status badge
#         self._table.add_slot('body-cell-status', '''
#             <q-td :props="props">
#                 <q-badge 
#                     :color="props.row.status_color"
#                     :label="props.row.status_label"
#                     outline
#                 />
#             </q-td>
#         ''')
        
#         # Life value with formatting
#         self._table.add_slot('body-cell-life', '''
#             <q-td :props="props">
#                 <span v-if="props.row.life !== null" 
#                       :class="props.row.life < 10 ? 'text-red-600 font-bold' : 
#                               props.row.life < 25 ? 'text-orange-600' : ''">
#                     {{ props.row.life.toFixed(1) }}
#                 </span>
#                 <span v-else class="text-gray-400">-</span>
#             </q-td>
#         ''')
        
#         # Actions
#         self._table.add_slot('body-cell-actions', '''
#             <q-td :props="props">
#                 <q-btn flat round dense icon="play_arrow" size="sm" color="primary"
#                        @click.stop="$parent.$emit('run-single', props.row)">
#                     <q-tooltip>Run</q-tooltip>
#                 </q-btn>
#                 <q-btn flat round dense icon="open_in_new" size="sm"
#                        @click.stop="$parent.$emit('open-detail', props.row)">
#                     <q-tooltip>Open Details</q-tooltip>
#                 </q-btn>
#                 <q-btn flat round dense icon="delete" size="sm" color="negative"
#                        @click.stop="$parent.$emit('delete', props.row)">
#                     <q-tooltip>Delete</q-tooltip>
#                 </q-btn>
#             </q-td>
#         ''')
        
#         # Event handlers
#         self._table.on('select-all', lambda e: self.handlers.on_select_all(e.args))
#         self._table.on('toggle-select', lambda e: self._on_toggle_select(e.args))
#         self._table.on('run-single', lambda e: self._on_run_single(e.args))
#         self._table.on('open-detail', lambda e: self._on_open_detail(e.args))
#         self._table.on('delete', lambda e: self._on_delete(e.args))
        
#         # Row click for focus
#         self._table.on('row-click', lambda e: self._on_row_click(e.args))
    
#     def _on_toggle_select(self, row_data):
#         """Handle selection toggle."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             self.handlers.on_toggle_selection(session_id)
    
#     def _on_run_single(self, row_data):
#         """Handle run single session."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             import asyncio
#             asyncio.create_task(self.handlers.on_run_single(session_id))
    
#     def _on_open_detail(self, row_data):
#         """Handle open in detail view."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#         else:
#             session_id = row_data
        
#         if session_id:
#             self.handlers.on_open_session_detail(session_id)
    
#     def _on_delete(self, row_data):
#         """Handle delete with confirmation."""
#         if isinstance(row_data, dict):
#             session_id = row_data.get('id')
#             name = row_data.get('name', 'Session')
#         else:
#             session_id = row_data
#             name = 'Session'
        
#         if not session_id:
#             return
        
#         with ui.dialog() as dialog, ui.card().classes('w-72'):
#             ui.label('Delete Session?').classes('text-lg font-bold')
#             ui.label(f'Delete "{name}"? This cannot be undone.').classes('text-gray-600')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def confirm():
#                     await self.handlers.on_delete_session(session_id)
#                     dialog.close()
                
#                 ui.button('Delete', on_click=confirm, color='negative')
        
#         dialog.open()
    
#     def _on_row_click(self, event_args):
#         """Handle row click to focus session."""
#         # event_args is (event, row, index)
#         if isinstance(event_args, (list, tuple)) and len(event_args) >= 2:
#             row = event_args[1]
#             if isinstance(row, dict):
#                 session_id = row.get('id')
#                 if session_id:
#                     self.handlers.on_focus_session(session_id)
    
#     def refresh(self):
#         """Refresh table."""
#         self._rebuild()






# app/screens/fatigue/batch/components/sessions_table.py
"""Sessions table for batch screen."""

from nicegui import ui
from typing import TYPE_CHECKING
from app.services.fatigue.types import CrackLocation, WeldType, Zone

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class SessionsTable:
    """
    Interactive sessions table with selection, sorting, filtering.
    
    Each row represents a FatigueSession (what used to be called "joint").
    """
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._container = None
        self._table = None
        self._build()
    
    

    # def _build(self):
    #     self._container = ui.column().classes('w-full h-full')
    #     self._rebuild()
    def _build(self):
        self._container = ui.column().classes('w-full h-full')
        
        # Add CSS to constrain table width
        ui.add_head_html('''
        <style>
        .q-table__container {
            max-width: 100% !important;
            overflow-x: auto !important;
        }
        </style>
        ''')
        
        self._rebuild()

    
    def _rebuild(self):
        self._container.clear()
        
        with self._container:
            # ===============================================================
            # TABLE TOOLBAR - built once, not rebuilt on search
            # ===============================================================
            with ui.row().classes(
                'items-center justify-between px-3 py-2 bg-gray-100 rounded-md'
            ).style('width: calc(100% - 32px); margin-left: 16px; margin-right: 16px;'):
                # Left - title and count
                # with ui.row().classes('items-center gap-2'):
                #     ui.label('Sessions').classes('font-bold')
                #     ui.badge(f'{self.state.total_count}').props('outline color=grey')
                    
                #     # Selection info
                #     if self.state.has_selection:
                #         ui.badge(f'{len(self.state.selected_session_ids)} selected', color='primary').props('outline')

                # Left - title and count
                with ui.row().classes('items-center gap-2'):
                    ui.label('Sessions').classes('font-bold')
                    ui.badge(f'{self.state.total_count}').props('outline color=grey').classes('q-px-sm q-py-xs')
                    
                    # Selection info
                    if self.state.has_selection:
                        ui.badge(f'{len(self.state.selected_session_ids)} selected', color='primary').props('outline').classes('q-px-sm q-py-xs')
                
                # Right - search, add, filter, bulk actions
                with ui.row().classes('items-center gap-3'):
                    # Search - update state directly, refresh only table content
                    ui.input(
                        placeholder='Search...',
                        value=self.state.search_query
                    ).classes('w-40').props('dense clearable').on(
                        'update:model-value',
                        lambda e: self._on_search(e.args if e.args else '')
                    )
                    
                    # Add button
                    ui.button('Add', icon='add',
                            on_click=lambda: self._show_add_dialog()
                    ).props('flat dense color=primary').tooltip('Add session manually')
                    
                    # Status filter
                    ui.select(
                        options={
                            None: 'All',
                            'pending': 'Pending',
                            'complete': 'Complete',
                            'stale': 'Needs Recalc'
                        },
                        value=self.state.filter_status,
                        on_change=lambda e: self.handlers.on_filter_change(e.value)
                    ).props('dense borderless').style('min-width: 70px;')
                    
                    # Bulk actions (visible when selected)
                    if self.state.has_selection:
                        ui.button(icon='play_arrow',
                                on_click=self._run_selected
                        ).props('flat dense color=primary').tooltip('Run selected')
                        
                        ui.button(icon='delete',
                                on_click=lambda: self._delete_selected()
                        ).props('flat dense color=negative').tooltip('Delete selected')
            
            # ===============================================================
            # TABLE CONTENT - this gets rebuilt on search/filter
            # ===============================================================
            self._table_container = ui.scroll_area().classes('w-full flex-grow')
            with self._table_container:
                self._build_table_content()

    


    def _on_search(self, query: str):
        """Handle search - only rebuild table content, not toolbar."""
        self.state.search_query = query
        self._rebuild_table_content()

    def _rebuild_table_content(self):
        """Rebuild only the table content, preserving toolbar."""
        if self._table_container:
            self._table_container.clear()
            with self._table_container:
                self._build_table_content()

    def _build_table_content(self):
        """Build the actual table."""
        sessions = self.state.get_filtered_sessions()
        
        if not sessions:
            # Empty state
            with ui.column().classes('w-full items-center justify-center py-16'):
                ui.icon('inbox', size='4rem', color='grey')
                if self.state.total_count == 0:
                    ui.label('No sessions yet').classes('text-lg text-gray-400')
                    ui.label('Import from Excel or add manually').classes('text-sm text-gray-400')
                    ui.button('Add Session', icon='add',
                             on_click=lambda: self._show_add_dialog()
                    ).props('flat color=primary').classes('mt-4')
                else:
                    ui.label('No sessions match filter').classes('text-lg text-gray-400')
            return
        
        # Build rows data
        rows = []
        for item in sessions:
            s = item.session
            a = item.analysis
            
            # Determine status
            if a is None:
                status = 'pending'
                status_label = 'Pending'
                status_color = 'grey'
            elif item.needs_recalc:
                status = 'stale'
                status_label = 'Stale'
                status_color = 'orange'
            else:
                status = 'complete'
                status_label = 'Complete'
                status_color = 'green'
            
            # ================================================================
            # PRESET INFO (NEW)
            # ================================================================
            preset_name = None
            preset_modified = False
            
            if getattr(s, 'applied_preset_id', None):
                preset = self.handlers.get_preset_info(s.applied_preset_id)
                if preset:
                    preset_name = preset.get('name', 'Unknown')
                    preset_modified = self.handlers.check_modified_from_preset(s)
                else:
                    preset_name = '(deleted)'
                    preset_modified = False
                    
            rows.append({
                'id': s.id,
                'name': s.name,
                'weld_type': s.weld_type,
                'zone': s.zone,
                'location': s.crack_location,
                'initial_a': s.initial_a_mm,
                'initial_2c': s.initial_2c_mm,
                'life': a.remaining_life_years if a else None,
                'failure_mode': a.failure_mode if a else None,
                'status': status,
                'status_label': status_label,
                'status_color': status_color,
                'selected': s.id in self.state.selected_session_ids,
                'preset_name': preset_name,
                'preset_modified': preset_modified,
            })
        
        # Define columns
        # columns = [
        #     {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'style': 'width: 40px'},
        #     {'name': 'name', 'label': 'Name', 'field': 'name', 'sortable': True, 'align': 'left'},
        #     {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'sortable': True, 'align': 'center'},
        #     {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'sortable': True, 'align': 'center'},
        #     {'name': 'location', 'label': 'Location', 'field': 'location', 'align': 'center'},
        #     {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'right'},
        #     {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'right'},
        #     {'name': 'status', 'label': 'Status', 'field': 'status_label', 'sortable': True, 'align': 'center'},
        #     {'name': 'life', 'label': 'Life (yrs)', 'field': 'life', 'sortable': True, 'align': 'right'},
        #     {'name': 'actions', 'label': '', 'field': 'actions', 'align': 'center', 'style': 'width: 100px'},
        # ]
        # columns = [
        #     {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'style': 'width: 5%'},
        #     {'name': 'name', 'label': 'Name', 'field': 'name', 'sortable': True, 'align': 'left', 'style': 'width: 18%'},
        #     {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'sortable': True, 'align': 'center', 'style': 'width: 8%'},
        #     {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'sortable': True, 'align': 'center', 'style': 'width: 7%'},
        #     {'name': 'location', 'label': 'Location', 'field': 'location', 'align': 'center', 'style': 'width: 10%'},
        #     {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'center', 'style': 'width: 10%'},
        #     {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'center', 'style': 'width: 10%'},
        #     {'name': 'status', 'label': 'Status', 'field': 'status_label', 'sortable': True, 'align': 'center', 'style': 'width: 12%'},
        #     {'name': 'life', 'label': 'Life (yrs)', 'field': 'life', 'sortable': True, 'align': 'center', 'style': 'width: 10%'},
        #     {'name': 'actions', 'label': '', 'field': 'actions', 'align': 'center', 'style': 'width: 10%'},
        # ]
        columns = [
            {'name': 'select', 'label': '', 'field': 'select', 'align': 'center', 'style': 'width: 5%'},
            {'name': 'name', 'label': 'Name', 'field': 'name', 'sortable': True, 'align': 'left', 'style': 'width: 18%'},
            {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'sortable': True, 'align': 'center', 'style': 'width: 7%'},
            {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'sortable': True, 'align': 'center', 'style': 'width: 7%'},
            {'name': 'location', 'label': 'Location', 'field': 'location', 'align': 'center', 'style': 'width: 8%'},
            {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'center', 'style': 'width: 8%'},
            {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'center', 'style': 'width: 8%'},
            # {'name': 'preset', 'label': 'Preset', 'field': 'preset_name', 'sortable': True, 'align': 'left', 'style': 'width: 8%'},  # NEW
            {'name': 'preset', 'label': 'Preset', 'field': 'preset_name', 'sortable': True, 'align': 'left', 'classes': 'col-preset', 'headerClasses': 'col-preset', 'style': 'width: 8%'},
            {'name': 'status', 'label': 'Status', 'field': 'status_label', 'sortable': True, 'align': 'center', 'style': 'width: 11%'},
            {'name': 'life', 'label': 'Life (yrs)', 'field': 'life', 'sortable': True, 'align': 'center', 'style': 'width: 10%'},
            {'name': 'actions', 'label': '', 'field': 'actions', 'align': 'center', 'style': 'width: 11%'},
        ]
        
        # Create table
        self._table = ui.table(
            columns=columns,
            rows=rows,
            row_key='id',
            pagination={'rowsPerPage': 50, 'sortBy': self.state.sort_column}
        ).classes('w-full').props('flat bordered')
        
        # Custom slots
        
        # Selection checkbox
        self._table.add_slot('header-cell-select', '''
            <q-th :props="props" auto-width>
                <q-checkbox
                    :model-value="''' + ('true' if self.state.all_selected else 'false') + '''"
                    @update:model-value="val => $parent.$emit('select-all', val)"
                />
            </q-th>
        ''')
        
        self._table.add_slot('body-cell-select', '''
            <q-td :props="props" auto-width>
                <q-checkbox
                    :model-value="props.row.selected"
                    @update:model-value="val => $parent.$emit('toggle-select', props.row)"
                />
            </q-td>
        ''')
        
        # Status badge
        self._table.add_slot('body-cell-status', '''
            <q-td :props="props">
                <q-badge 
                    :color="props.row.status_color"
                    :label="props.row.status_label"
                    outline
                    class="q-px-sm q-py-xs"
                />
            </q-td>
        ''')
        
        # Preset with modified badge
        # self._table.add_slot('body-cell-preset', '''
        #     <q-td :props="props">
        #         <div v-if="props.row.preset_name" class="flex items-center gap-1">
        #             <span class="text-sm" :class="props.row.preset_name === '(deleted)' ? 'text-gray-400 italic' : ''">
        #                 {{ props.row.preset_name }}
        #             </span>
        #             <span v-if="props.row.preset_modified" 
        #                   class="w-2 h-2 rounded-full bg-orange-500 inline-block"
        #                   style="min-width: 8px; min-height: 8px;">
        #                 <q-tooltip>Modified from preset</q-tooltip>
        #             </span>
        #         </div>
        #         <span v-else class="text-gray-400">-</span>
        #     </q-td>
        # ''')
        # Preset as badge with modified indicator
        self._table.add_slot('body-cell-preset', '''
            <q-td :props="props">
                <q-badge 
                    v-if="props.row.preset_name && props.row.preset_name !== '(deleted)'"
                    :color="props.row.preset_modified ? 'orange' : 'primary'"
                    :outline="!props.row.preset_modified"
                    class="q-px-sm q-py-xs"
                >
                    {{ props.row.preset_name }}<span v-if="props.row.preset_modified"> *</span>
                    <q-tooltip v-if="props.row.preset_modified">Modified from preset</q-tooltip>
                </q-badge>
                <q-badge 
                    v-else-if="props.row.preset_name === '(deleted)'"
                    color="grey"
                    outline
                    class="q-px-sm q-py-xs"
                >
                    (deleted)
                </q-badge>
                <span v-else class="text-gray-400">-</span>
            </q-td>
        ''')

        # Life value with formatting
        self._table.add_slot('body-cell-life', '''
            <q-td :props="props">
                <span v-if="props.row.life !== null" 
                      :class="props.row.life < 10 ? 'text-red-600 font-bold' : 
                              props.row.life < 25 ? 'text-orange-600' : ''">
                    {{ props.row.life.toFixed(1) }}
                </span>
                <span v-else class="text-gray-400">-</span>
            </q-td>
        ''')
        
        # Actions
        self._table.add_slot('body-cell-actions', '''
            <q-td :props="props">
                <q-btn flat round dense icon="play_arrow" size="sm" color="primary"
                       @click.stop="$parent.$emit('run-single', props.row)">
                    <q-tooltip>Run</q-tooltip>
                </q-btn>
                <q-btn flat round dense icon="open_in_new" size="sm"
                       @click.stop="$parent.$emit('open-detail', props.row)">
                    <q-tooltip>Open Details</q-tooltip>
                </q-btn>
                <q-btn flat round dense icon="delete" size="sm" color="negative"
                       @click.stop="$parent.$emit('delete', props.row)">
                    <q-tooltip>Delete</q-tooltip>
                </q-btn>
            </q-td>
        ''')
        
        # Event handlers
        self._table.on('select-all', lambda e: self.handlers.on_select_all(e.args))
        self._table.on('toggle-select', lambda e: self._on_toggle_select(e.args))
        self._table.on('run-single', lambda e: self._on_run_single(e.args))
        self._table.on('open-detail', lambda e: self._on_open_detail(e.args))
        self._table.on('delete', lambda e: self._on_delete(e.args))
        
        # Row click for focus
        self._table.on('row-click', lambda e: self._on_row_click(e.args))
    
    def _show_add_dialog(self):
        """Show dialog to manually add a session."""
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Add Session').classes('text-lg font-bold mb-2')
            
            # Form fields
            name_input = ui.input(
                label='Session Name / Joint ID',
                placeholder='e.g., J-001'
            ).classes('w-full')
            
            with ui.row().classes('w-full gap-2'):
                weld_type = ui.select(
                    label='Weld Type',
                    options={wt.value: wt.display_name for wt in WeldType},
                    value=WeldType.PIPE_PIPE.value
                ).classes('flex-grow')
                
                zone = ui.select(
                    label='Zone',
                    options={z.value: f'{z.value}' for z in Zone},
                    value=Zone.A.value
                ).classes('w-20')
            
            crack_location = ui.select(
                label='Crack Location',
                options={loc.value: loc.display_name for loc in CrackLocation},
                value=CrackLocation.PLATE.value
            ).classes('w-full')
            
            with ui.row().classes('w-full gap-2'):
                initial_a = ui.number(
                    label='Initial a (mm)',
                    value=0.5,
                    min=0.1,
                    step=0.1,
                    format='%.2f'
                ).classes('flex-grow')
                
                initial_2c = ui.number(
                    label='Initial 2c (mm)',
                    value=2.0,
                    min=0.1,
                    step=0.1,
                    format='%.2f'
                ).classes('flex-grow')
            
            # Embedment (only for embedded cracks)
            embedment_row = ui.row().classes('w-full')
            embedment_row.set_visibility(False)
            with embedment_row:
                embedment = ui.number(
                    label='Embedment p (mm)',
                    value=0.0,
                    min=0.0,
                    step=0.1,
                    format='%.2f'
                ).classes('w-full')
            
            # Show/hide embedment based on location
            def on_location_change(e):
                embedment_row.set_visibility(crack_location.value in ('EMB', 'EPL'))
            crack_location.on('update:model-value', on_location_change)
            
            ui.separator()
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def add_session():
                    if not name_input.value:
                        ui.notify('Name is required', type='warning')
                        return
                    
                    data = {
                        'weld_type': weld_type.value,
                        'zone': zone.value,
                        'crack_location': crack_location.value,
                        'initial_a_mm': initial_a.value,
                        'initial_2c_mm': initial_2c.value,
                        'embedment_p_mm': embedment.value if crack_location.value in ('EMB', 'EPL') else 0,
                    }
                    
                    await self.handlers.on_add_session_manual(name_input.value, data)
                    dialog.close()
                
                ui.button('Add', on_click=add_session, color='primary')
        
        dialog.open()
    
    # def _run_selected(self):
    #     """Run all selected sessions."""
    #     import asyncio
    #     asyncio.create_task(self.handlers.on_run_selected())
    async def _run_selected(self):
        """Run all selected sessions."""
        await self.handlers.on_run_selected()
    
    def _delete_selected(self):
        """Delete selected sessions with confirmation."""
        count = len(self.state.selected_session_ids)
        
        with ui.dialog() as dialog, ui.card().classes('w-72'):
            ui.label('Delete Sessions?').classes('text-lg font-bold')
            ui.label(f'Delete {count} selected sessions? This cannot be undone.').classes('text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def confirm():
                    await self.handlers.on_delete_selected()
                    dialog.close()
                
                ui.button('Delete', on_click=confirm, color='negative')
        
        dialog.open()
    
    def _on_toggle_select(self, row_data):
        """Handle selection toggle."""
        if isinstance(row_data, dict):
            session_id = row_data.get('id')
        else:
            session_id = row_data
        
        if session_id:
            self.handlers.on_toggle_selection(session_id)
    
    # def _on_run_single(self, row_data):
    #     """Handle run single session."""
    #     if isinstance(row_data, dict):
    #         session_id = row_data.get('id')
    #     else:
    #         session_id = row_data
        
    #     if session_id:
    #         import asyncio
    #         asyncio.create_task(self.handlers.on_run_single(session_id))

    async def _on_run_single(self, row_data):
        """Handle run single session."""
        if isinstance(row_data, dict):
            session_id = row_data.get('id')
        else:
            session_id = row_data
        
        if session_id:
            await self.handlers.on_run_single(session_id)
    
    def _on_open_detail(self, row_data):
        """Handle open in detail view."""
        if isinstance(row_data, dict):
            session_id = row_data.get('id')
        else:
            session_id = row_data
        
        if session_id:
            self.handlers.on_open_session_detail(session_id)
    
    def _on_delete(self, row_data):
        """Handle delete with confirmation."""
        if isinstance(row_data, dict):
            session_id = row_data.get('id')
            name = row_data.get('name', 'Session')
        else:
            session_id = row_data
            name = 'Session'
        
        if not session_id:
            return
        
        with ui.dialog() as dialog, ui.card().classes('w-72'):
            ui.label('Delete Session?').classes('text-lg font-bold')
            ui.label(f'Delete "{name}"? This cannot be undone.').classes('text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def confirm():
                    await self.handlers.on_delete_session(session_id)
                    dialog.close()
                
                ui.button('Delete', on_click=confirm, color='negative')
        
        dialog.open()
    
    def _on_row_click(self, event_args):
        """Handle row click to focus session."""
        # event_args is (event, row, index)
        if isinstance(event_args, (list, tuple)) and len(event_args) >= 2:
            row = event_args[1]
            if isinstance(row, dict):
                session_id = row.get('id')
                if session_id:
                    self.handlers.on_focus_session(session_id)
    
    def refresh(self):
        """Refresh table."""
        self._rebuild()













