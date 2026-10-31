"""
Dialog components for the corrosion session manager.
"""

from typing import TYPE_CHECKING, Dict, Any, Callable
from nicegui import ui
from datetime import datetime
from pathlib import Path

if TYPE_CHECKING:
    from app.app_context import AppContext


def create_new_dialog(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item_type: str,
    on_refresh: Callable,
) -> None:
    """Open dialog to create new session or batch."""
    is_batch = item_type == 'batch'
    entity_name = 'Batch' if is_batch else 'Session'
    
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        with ui.column().classes('w-full gap-4'):
            # Header
            with ui.row().classes('items-center gap-2'):
                icon_bg = 'bg-green-100' if is_batch else 'bg-indigo-100'
                icon_color = 'text-green-600' if is_batch else 'text-indigo-600'
                icon_name = 'batch_prediction' if is_batch else 'grid_on'
                
                with ui.element('div').classes(f'w-8 h-8 rounded-lg flex items-center justify-center {icon_bg}'):
                    ui.icon(icon_name, size='xs').classes(icon_color)
                ui.label(f'New {entity_name}').classes('text-lg font-semibold')
            
            # Name input
            name_input = ui.input(
                label=f'{entity_name} Name',
                value=f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            ).classes('w-full')
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_create():
                    name = name_input.value.strip()
                    if not name:
                        name = f"{entity_name} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    try:
                        if is_batch:
                            entity_id = ctx.batch_service.create_batch_session(name=name)
                            dialog.close()
                            ui.navigate.to(f'/corrosion/lml/batch/{entity_id}')
                        else:
                            entity_id = ctx.session_service.create_session(
                                session_type='single',
                                name=name
                            )
                            dialog.close()
                            ui.navigate.to(f'/corrosion/lml/session/{entity_id}/grid')
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Create', on_click=do_create).props('unelevated color=primary')
    
    dialog.open()


def confirm_delete_dialog(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: Dict[str, Any],
    item_type: str,
    on_refresh: Callable,
) -> None:
    """Open dialog to confirm deletion of session or batch."""
    name = item.get('name') or 'Unnamed'
    is_batch = item_type == 'batch'
    entity_name = 'batch' if is_batch else 'session'
    
    with ui.dialog() as dialog, ui.card().classes('w-80'):
        with ui.column().classes('w-full gap-4'):
            # Header
            with ui.row().classes('items-center gap-2'):
                ui.icon('warning', color='negative')
                ui.label(f'Delete {entity_name}?').classes('font-semibold')
            
            ui.label(f'"{name}"').classes('text-gray-600')
            ui.label('This cannot be undone.').classes('text-sm text-gray-500')
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_delete():
                    try:
                        item_id = item.get('id')
                        # if is_batch:
                        #     ctx.batch_service.delete_batch_session(item_id)
                        #     state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                        #     state['batch_items'].pop(item_id, None)
                        # else:
                        #     ctx.session_service.delete_session(item_id)
                        #     state['sessions'] = ctx.session_service.get_recent(limit=100) or []

                        if is_batch:
                            ctx.batch_service.delete_batch_session(item_id)
                            state['batches'] = [b for b in state['batches'] if b.get('id') != item_id]
                            state['batch_items'].pop(item_id, None)
                            state['total_batches_count'] = max(0, state['total_batches_count'] - 1)
                            state['batches_loaded'] = len(state['batches'])
                        else:
                            ctx.session_service.delete_session(item_id)
                            state['sessions'] = [s for s in state['sessions'] if s.get('id') != item_id]
                            state['total_sessions_count'] = max(0, state['total_sessions_count'] - 1)
                            state['sessions_loaded'] = len(state['sessions'])
                        
                        if state.get('selected_item') and state['selected_item'].get('id') == item_id:
                            state['selected_item'] = None
                            state['selected_type'] = None
                        
                        dialog.close()
                        ui.notify(f'Deleted: {name}', type='info')
                        on_refresh()
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Delete', on_click=do_delete).props('unelevated color=negative')
    
    dialog.open()


def confirm_delete_batch_item_dialog(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: Dict[str, Any],
    batch_id: str,
    on_refresh: Callable,
) -> None:
    """Open dialog to confirm removal of batch item."""
    filename = item.get('filename', 'Unknown')
    item_id = item.get('id')
    
    with ui.dialog() as dialog, ui.card().classes('w-80'):
        with ui.column().classes('w-full gap-4'):
            # Header
            with ui.row().classes('items-center gap-2'):
                ui.icon('warning', color='negative')
                ui.label('Remove from batch?').classes('font-semibold')
            
            ui.label(f'"{filename}"').classes('text-gray-600')
            ui.label('This will remove the file from the batch.').classes('text-sm text-gray-500')
            
            # Actions
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                def do_delete():
                    try:
                        ctx.batch_service.remove_batch_item(batch_id, item_id)
                        
                        # Clear from cache
                        if batch_id in state.get('batch_items', {}):
                            state['batch_items'][batch_id] = [
                                i for i in state['batch_items'][batch_id]
                                if i.get('id') != item_id
                            ]
                        
                        # Clear selection
                        if state.get('selected_item') and state['selected_item'].get('id') == item_id:
                            state['selected_item'] = None
                            state['selected_type'] = None
                        
                        # Reload batches
                        # state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                        for b in state['batches']:
                            if b.get('id') == batch_id:
                                b['total_files'] = max(0, b.get('total_files', 1) - 1)
                                if b.get('completed', 0) > 0 and item.get('status') == 'complete':
                                    b['completed'] = max(0, b['completed'] - 1)
                                break
                        
                        dialog.close()
                        ui.notify(f'Removed: {filename}', type='info')
                        on_refresh()
                    except Exception as e:
                        ui.notify(f'Error: {e}', type='negative')
                
                ui.button('Remove', on_click=do_delete).props('unelevated color=negative')
    
    dialog.open()


def open_import_dialog(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_refresh: Callable,
) -> None:
    """Open dialog to import .corr packages."""
    import tempfile
    
    async def handle_import(e):
        try:
            from app.services.sharing_service import SharingService
            
            content = e.content.read() if hasattr(e.content, 'read') else e.content
            tmp = Path(tempfile.mktemp(suffix='.corr'))
            tmp.write_bytes(content)
            
            sharing = SharingService(ctx)
            result = sharing.import_package(tmp)
            tmp.unlink(missing_ok=True)
            
            dialog.close()
            ui.notify(f"Imported: {result['name']}", type='positive')
            
            # Navigate based on import type
            if result.get('type') == 'session':
                ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')
            elif result.get('type') == 'batch':
                ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
            else:
                # Refresh lists
                state['sessions'] = ctx.session_service.get_recent(limit=100) or []
                state['batches'] = ctx.batch_service.list_batch_sessions(limit=100) or []
                on_refresh()
        except Exception as ex:
            ui.notify(f'Import failed: {ex}', type='negative')
    
    with ui.dialog() as dialog, ui.card().classes('w-96'):
        ui.label('Import Package').classes('text-lg font-semibold mb-3')
        ui.label('Supports sessions and batch packages (.corr)').classes('text-sm text-gray-500 mb-3')
        ui.upload(
            label='Select .corr file',
            auto_upload=True,
            on_upload=handle_import,
            max_files=1
        ).props('accept=".corr,.zip"').classes('w-full')
        ui.button('Cancel', on_click=dialog.close).props('flat').classes('mt-3')
    
    dialog.open()


def export_session(ctx: 'AppContext', item: Dict[str, Any]) -> None:
    """Export a session as .corr package."""
    try:
        from app.services.sharing_service import SharingService
        
        session_id = item.get('id')
        sharing = SharingService(ctx)
        
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_session(session_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        _open_folder(zip_path.parent)
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def export_batch(ctx: 'AppContext', item: Dict[str, Any]) -> None:
    """Export a batch as .corr package."""
    try:
        from app.services.sharing_service import SharingService
        
        batch_id = item.get('id')
        sharing = SharingService(ctx)
        
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_batch(batch_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        _open_folder(zip_path.parent)
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def export_batch_item(ctx: 'AppContext', batch_id: str, item_id: str) -> None:
    """Export a batch item by creating session first."""
    try:
        from app.services.sharing_service import SharingService
        
        session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
        sharing = SharingService(ctx)
        
        downloads = Path.home() / 'Downloads'
        zip_path = sharing.export_session(session_id, downloads)
        
        size_kb = zip_path.stat().st_size / 1024
        ui.notify(f'Exported: {zip_path.name} ({size_kb:.0f} KB)', type='positive')
        
        _open_folder(zip_path.parent)
    except Exception as e:
        ui.notify(f'Export failed: {e}', type='negative')


def _open_folder(folder: Path) -> None:
    """Open folder in system file explorer."""
    import platform
    import os
    
    if platform.system() == 'Windows':
        os.startfile(folder)
    elif platform.system() == 'Darwin':
        os.system(f'open "{folder}"')
    else:
        os.system(f'xdg-open "{folder}"')