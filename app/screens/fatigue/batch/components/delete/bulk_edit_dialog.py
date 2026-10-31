# app/screens/fatigue/batch/components/bulk_edit_dialog.py
"""Bulk edit dialog component."""

from nicegui import ui
from typing import TYPE_CHECKING

from app.services.fatigue.types import Zone, WeldType, CrackLocation

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers


class BulkEditDialog:
    """Dialog for bulk editing selected joints."""
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._dialog = None
        self._build()
    
    def _build(self):
        with ui.dialog() as self._dialog, ui.card().classes('w-96'):
            ui.label('Bulk Edit').classes('text-xl font-bold')
            ui.label(f'{len(self.state.selected_joint_ids)} joints selected').classes('text-sm text-grey')
            
            ui.separator()
            
            with ui.column().classes('w-full gap-4'):
                # Zone
                with ui.row().classes('w-full items-center'):
                    zone_check = ui.checkbox('Zone')
                    zone_select = ui.select(
                        options={z.value: f'Zone {z.value}' for z in Zone},
                        value='A'
                    ).classes('flex-grow')
                    zone_select.bind_enabled_from(zone_check, 'value')
                
                # Weld type
                with ui.row().classes('w-full items-center'):
                    weld_check = ui.checkbox('Weld Type')
                    weld_select = ui.select(
                        options={'A': 'Box End (A)', 'B': 'Pipe-Pipe (B)', 'C': 'Pin End (C)'},
                        value='B'
                    ).classes('flex-grow')
                    weld_select.bind_enabled_from(weld_check, 'value')
                
                # Crack location
                with ui.row().classes('w-full items-center'):
                    loc_check = ui.checkbox('Crack Location')
                    loc_select = ui.select(
                        options={
                            'EXT': 'External',
                            'INT': 'Internal',
                            'EMB': 'Embedded'
                        },
                        value='EXT'
                    ).classes('flex-grow')
                    loc_select.bind_enabled_from(loc_check, 'value')
            
            ui.separator()
            
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=self._dialog.close).props('flat')
                
                async def apply():
                    if zone_check.value:
                        await self.handlers.on_bulk_edit('zone', zone_select.value)
                    if weld_check.value:
                        await self.handlers.on_bulk_edit('weld_type', weld_select.value)
                    if loc_check.value:
                        await self.handlers.on_bulk_edit('crack_location', loc_select.value)
                    self._dialog.close()
                
                ui.button('Apply', on_click=apply, color='primary')
    
    def open(self):
        self._dialog.open()
    
    def close(self):
        self._dialog.close()