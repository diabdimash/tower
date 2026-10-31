# app/screens/fatigue/batch/components/joints_table.py
"""Joints table component."""

from nicegui import ui
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import FatigueBatchState, JointRow
    from ..handlers import FatigueBatchHandlers


class JointsTable:
    """Interactive joints table with selection, sorting, and filtering."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._table_container = None
        self._build()
    
    def _build(self):
        with ui.column().classes('w-full h-full'):
            # Toolbar
            with ui.row().classes('w-full items-center justify-between p-2 bg-grey-1'):
                # Left - selection actions
                with ui.row().classes('items-center gap-2'):
                    ui.checkbox('Select All', on_change=lambda e: 
                        self.handlers.on_select_all() if e.value else self.handlers.on_deselect_all())
                    
                    if self.state.has_selection:
                        ui.label(f'{len(self.state.selected_joint_ids)} selected').classes('text-sm text-grey')
                        ui.button('Delete', icon='delete', 
                                 on_click=self.handlers.on_delete_selected).props('flat dense color=red')
                        ui.button('Reset', icon='refresh',
                                 on_click=self.handlers.on_reset_selected).props('flat dense')
                        ui.button('Run Selected', icon='play_arrow',
                                 on_click=self.handlers.on_run_selected).props('flat dense color=primary')
                
                # Right - filter
                with ui.row().classes('items-center gap-2'):
                    ui.label('Filter:').classes('text-sm')
                    ui.select(
                        options={
                            None: 'All',
                            'pending': 'Pending',
                            'complete': 'Complete',
                            'error': 'Error'
                        },
                        value=self.state.table_filter_status,
                        on_change=lambda e: self.handlers.on_filter_status(e.value)
                    ).props('dense').classes('w-28')
            
            # Table
            self._table_container = ui.column().classes('w-full flex-grow overflow-auto')
            self._build_table()
    
    def _build_table(self):
        """Initial build."""
        self._table_container.clear()
        with self._table_container:
            self._build_table_content()

    def _build_table_content(self):
        """Build the actual table content."""
        rows = []
        for j in self.state.get_filtered_joints():
            rows.append({
                'id': j.db_id,
                'joint_id': j.joint_id,
                'weld_type': j.weld_type,
                'zone': j.zone,
                'crack_location': j.crack_location,
                'initial_a': j.initial_a,
                'initial_2c': j.initial_2c,
                'status': j.status,
                'remaining_life': f'{j.remaining_life:.1f}' if j.remaining_life else '-',
                'failure_mode': j.failure_mode or '-',
                'selected': j.selected,
                'error': j.error_message,
            })
        
        if rows:
            columns = [
                {'name': 'joint_id', 'label': 'Joint ID', 'field': 'joint_id', 'sortable': True, 'align': 'left'},
                {'name': 'weld_type', 'label': 'Weld', 'field': 'weld_type', 'align': 'left'},
                {'name': 'zone', 'label': 'Zone', 'field': 'zone', 'align': 'left'},
                {'name': 'location', 'label': 'Location', 'field': 'crack_location', 'align': 'left'},
                {'name': 'initial_a', 'label': 'a (mm)', 'field': 'initial_a', 'align': 'right'},
                {'name': 'initial_2c', 'label': '2c (mm)', 'field': 'initial_2c', 'align': 'right'},
                {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
                {'name': 'life', 'label': 'Life (yrs)', 'field': 'remaining_life', 'sortable': True, 'align': 'right'},
                {'name': 'actions', 'label': 'Actions', 'field': 'actions', 'align': 'center'},  # ADD THIS
            ]
            
            table = ui.table(
                columns=columns,
                rows=rows,
                row_key='id',
                pagination={'rowsPerPage': 50}
            ).classes('w-full')
            
            # ADD: Status badge slot
            table.add_slot('body-cell-status', '''
                <q-td :props="props">
                    <q-badge 
                        :color="props.row.status === 'complete' ? 'green' : 
                                props.row.status === 'error' ? 'red' : 
                                props.row.status === 'processing' ? 'blue' : 'grey'">
                        {{ props.row.status }}
                    </q-badge>
                </q-td>
            ''')
            
            # ADD: Actions slot
            table.add_slot('body-cell-actions', '''
                <q-td :props="props">
                    <q-btn flat round dense icon="open_in_new" color="primary" size="sm"
                        @click="$parent.$emit('open', props.row)">
                        <q-tooltip>Open Details</q-tooltip>
                    </q-btn>
                    <q-btn flat round dense icon="delete" color="negative" size="sm"
                        @click="$parent.$emit('delete', props.row)">
                        <q-tooltip>Delete</q-tooltip>
                    </q-btn>
                </q-td>
            ''')
            
            # ADD: Event handlers
            table.on('open', lambda e: self._open_joint(e.args['id']))
            table.on('delete', lambda e: self._delete_joint(e.args['id']))
        else:
            with ui.column().classes('w-full items-center py-12'):
                ui.icon('inbox').classes('text-6xl text-grey-4')
                ui.label('No joints imported').classes('text-grey-6')

    # ADD these two new methods to JointsTable class:

    def _open_joint(self, db_id: str):
        """Open joint in single analysis mode."""
        ui.navigate.to(f'/fatigue/session/{self.state.session_id}/joint/{db_id}')

    def _delete_joint(self, db_id: str):
        """Delete a joint with confirmation."""
        with ui.dialog() as dialog, ui.card().classes('w-72'):
            ui.label('Delete Joint?').classes('text-lg font-bold')
            ui.label('This cannot be undone.').classes('text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def confirm():
                    try:
                        self.handlers.ctx.fatigue_engine.service.delete_joint(db_id)
                        self.state.joints = [j for j in self.state.joints if j.db_id != db_id]
                        dialog.close()
                        self.refresh()
                        ui.notify('Joint deleted', type='info')
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Delete', on_click=confirm, color='negative')
        
        dialog.open()
    
    def refresh(self):
        """Refresh the table."""
        print(f"DEBUG JointsTable.refresh: {len(self.state.joints)} joints")  # DEBUG
        if self._table_container:
            self._table_container.clear()
            with self._table_container:
                self._build_table_content()