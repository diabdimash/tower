# app/components/sharing_ui.py
"""
NiceGUI UI components for session/batch export and import.

Integration:
    from app.components.sharing_ui import add_export_button, add_import_button
    
    # In session toolbar:
    add_export_button(ctx, session_id=current_session_id)
    
    # In batch toolbar:
    add_export_button(ctx, batch_id=current_batch_id)
    
    # In session selector / main screen:
    add_import_button(ctx, on_imported=lambda result: refresh_ui())
"""

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Optional

from nicegui import ui, app
from starlette.responses import FileResponse

if TYPE_CHECKING:
    from app.app_context import AppContext


# ===============================================================
#  EXPORT BUTTON
# ===============================================================

def add_export_button(ctx: 'AppContext',
                      session_id: str = None,
                      batch_id: str = None,
                      label: str = None,
                      icon: str = 'file_download',
                      color: str = 'primary'):
    """
    Add an export button. Provide exactly one of session_id or batch_id.
    Clicking triggers export and browser download.
    """
    from app.services.sharing_service import SharingService

    if not label:
        label = 'Export Session' if session_id else 'Export Batch'

    async def do_export():
        try:
            sharing = SharingService(ctx)
            output_dir = Path(tempfile.mkdtemp(prefix='corr_export_'))

            if session_id:
                zip_path = sharing.export_session(session_id, output_dir)
            elif batch_id:
                zip_path = sharing.export_batch(batch_id, output_dir)
            else:
                ui.notify('Nothing to export', type='warning')
                return

            # Serve file via a temporary download route
            route_id = zip_path.stem
            route_path = f'/download/{route_id}'

            @app.get(route_path)
            async def serve_download():
                return FileResponse(
                    path=str(zip_path),
                    filename=zip_path.name,
                    media_type='application/zip',
                )

            # Trigger browser download
            ui.download(route_path)

            size_kb = zip_path.stat().st_size / 1024
            if size_kb > 1024:
                ui.notify(f'Exported ({size_kb/1024:.1f} MB)', type='positive')
            else:
                ui.notify(f'Exported ({size_kb:.0f} KB)', type='positive')

        except Exception as e:
            ui.notify(f'Export failed: {e}', type='negative')
            print(f"Export error: {e}")

    ui.button(label, icon=icon, color=color, on_click=do_export)


# ===============================================================
#  IMPORT BUTTON
# ===============================================================

def add_import_button(ctx: 'AppContext',
                      on_imported: Optional[Callable] = None,
                      label: str = 'Import',
                      icon: str = 'file_upload',
                      color: str = 'secondary'):
    """
    Add an import button with file upload dialog.
    on_imported(result_dict) is called after successful import.
    """
    from app.services.sharing_service import SharingService

    async def handle_upload(e):
        """Process an uploaded .corr file."""
        try:
            # Save uploaded bytes to temp file
            content = e.content.read()
            tmp = Path(tempfile.mktemp(suffix='.corr', prefix='corr_import_'))
            tmp.write_bytes(content)

            sharing = SharingService(ctx)
            result = sharing.import_package(tmp)

            # Clean up temp file
            tmp.unlink(missing_ok=True)

            # Notify user
            if result['type'] == 'session':
                ui.notify(
                    f"Imported session: {result['name']} "
                    f"({result['datasets_imported']} datasets, "
                    f"{result['analyses_imported']} analyses)",
                    type='positive'
                )
            elif result['type'] == 'batch':
                ui.notify(
                    f"Imported batch: {result['name']} "
                    f"({result['items_imported']} items, "
                    f"{result['datasets_imported']} datasets)",
                    type='positive'
                )

            if on_imported:
                on_imported(result)

        except Exception as e:
            ui.notify(f'Import failed: {e}', type='negative')
            print(f"Import error: {e}")

    ui.upload(
        label=label,
        auto_upload=True,
        on_upload=handle_upload,
        max_files=1,
    ).props('accept=.corr,.zip').classes('max-w-xs')