from nicegui import ui
from datetime import datetime
from functools import partial

def show_batch_browser(ctx, on_select, current_batch_id=None):
    """Browse existing batch sessions with proper NiceGUI patterns."""

    with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
        # Header
        with ui.row().classes('items-center justify-between mb-4 w-full'):
            ui.label('Batch Sessions').classes('text-xl font-semibold')
            ui.button(icon='close', on_click=dialog.close).props('flat round dense')

        # Search (reactive, no external dict)
        search_input = ui.input(
            placeholder='Search batches...'
        ).props('outlined dense clearable').classes('w-full mb-4')

        # Sessions container + count
        sessions_container = ui.column().classes('gap-3 w-full max-h-[400px] overflow-y-auto px-1 py-1')
        count_label = ui.label('').classes('text-sm text-gray-500')

        # --- renderers ---
        def render_sessions():
            sessions_container.clear()

            all_sessions = ctx.batch_service.list_batch_sessions(limit=50) or []
            q = (search_input.value or '').strip().lower()

            if q:
                filtered = [s for s in all_sessions if q in (s.get('name') or '').lower()]
            else:
                filtered = all_sessions

            count_label.set_text(f'{len(filtered)} sessions')

            with sessions_container:
                if not filtered:
                    with ui.element('div').classes('text-center py-8 w-full'):
                        ui.icon('search_off' if q else 'folder_open').classes('text-6xl text-gray-300')
                        ui.label('No matching sessions' if q else 'No batch sessions found').classes('text-gray-500 mt-2')
                    return

                for s in filtered:
                    create_session_card(s, dialog, on_select, ctx, render_sessions)

        def create_session_card(session, dialog, on_select, ctx, refresh_callback):
            sid = session['id']
            total = session.get('total_files', 0)
            complete = session.get('complete_files', 0)

            with ui.element('div').classes('w-full'):
                card = ui.card().classes('p-3 hover:shadow-md transition-shadow cursor-pointer w-full border border-gray-200')

                # whole left area selects the session
                with card.on('click', partial(handle_select, dialog=dialog, on_select=on_select, batch_id=sid)):
                    with ui.row().classes('items-center justify-between w-full'):
                        with ui.column().classes('gap-1'):
                            with ui.row().classes('items-center gap-2'):
                                ui.label(session['name']).classes('font-semibold')
                                if total > 0 and complete == total:
                                    ui.chip('Complete', color='green').props('size=sm')
                                elif total > 0:
                                    ui.chip('New', color='blue').props('size=sm')
                            ui.label(f'{total} files • {str(session.get("created_at",""))[:10]}').classes('text-sm text-gray-600')

                        # right actions: stop propagation so card click doesn't fire
                        with ui.row().classes('gap-1'):
                            ui.button(icon='play_arrow') \
                              .props('flat round') \
                              .on('click.stop', partial(handle_select, dialog=dialog, on_select=on_select, batch_id=sid))

                            ui.button(icon='delete') \
                              .props('flat round color=red') \
                              .on('click.stop', partial(handle_delete, ctx=ctx, batch_id=sid, refresh_callback=refresh_callback))


        def handle_select(_event=None, *, dialog, on_select, batch_id):
            """Handle batch selection."""
            dialog.close()
            
            # Force navigation with JavaScript (always works)
            ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_id}"')
            
        def handle_delete(_event=None, *, ctx, batch_id, refresh_callback):
            def confirm_and_delete():
                ctx.batch_service.delete_batch_session(batch_id)
                ui.notify('Batch deleted', type='info')
                
                # If we deleted the current batch, navigate away
                if current_batch_id and batch_id == current_batch_id:
                    ui.navigate.to('/')  # Go to home
                else:
                    refresh_callback()  # Just refresh the list

            delete_batch_confirm(ctx, batch_id, on_deleted=confirm_and_delete)

        # Initial render
        render_sessions()

        # Live search while typing (NiceGUI pattern)
        # This fires on every keystroke and when the clear icon is clicked.
        search_input.on_value_change(lambda e: render_sessions())

        # Footer
        ui.separator().classes('my-4')
        with ui.row().classes('justify-between items-center w-full'):
            count_label
            # Don't close dialog before creating new batch
            ui.button(
                'Create New Batch',
                icon='add',
                on_click=lambda: create_new_batch_dialog(
                    ctx,
                    lambda bid: (
                        dialog.close(),  # Close browser dialog AFTER batch is created
                        ui.navigate.to(f'/corrosion/lml/batch/{bid}')
                    )
                )
            ).props('unelevated').classes('bg-indigo-600')

    dialog.open()


def delete_batch_confirm(ctx, batch_id, on_deleted=None):
    batch = ctx.batch_service.get_batch_session(batch_id)
    
    with ui.dialog() as confirm_dialog, ui.card().classes('w-[350px]'):
        ui.label('Delete Batch?').classes('text-lg font-semibold mb-2')

        if batch:
            ui.label(f'"{batch["name"]}"').classes('font-medium mb-2')
            ui.label(f'{batch.get("total_files", 0)} files will be deleted').classes('text-sm text-gray-600 mb-3')

        ui.label('This cannot be undone.').classes('text-sm text-red-600 mb-4')

        with ui.row().classes('justify-end gap-2 w-full'):
            ui.button('Cancel', on_click=confirm_dialog.close).props('flat')
            ui.button(
                'Delete',
                icon='delete',
                on_click=lambda: (
                    ctx.batch_service.delete_batch_session(batch_id),
                    confirm_dialog.close(),
                    ui.notify('Batch deleted', type='info'),
                    on_deleted() if on_deleted else None
                )
            ).props('unelevated color=red')

    confirm_dialog.open()


def create_new_batch_dialog(ctx, on_create):
    with ui.dialog() as dialog, ui.card().classes('w-[400px]'):
        ui.label('New Batch Session').classes('text-xl font-semibold mb-4')

        name_input = ui.input(
            'Batch Name',
            value=f'Batch {datetime.now().strftime("%Y-%m-%d %H:%M")}'
        ).props('outlined').classes('w-full mb-4')

        with ui.row().classes('justify-end gap-2 w-full'):
            ui.button('Cancel', on_click=dialog.close).props('flat')
            ui.button(
                'Create',
                icon='add',
                on_click=lambda: handle_batch_create(ctx, name_input.value, dialog, on_create)
            ).props('unelevated').classes('bg-indigo-600')

    dialog.open()


def handle_batch_create(ctx, name, dialog, on_create):
    """Handle batch creation with forced navigation."""
    batch_id = ctx.batch_service.create_batch_session(name=name)
    dialog.close()
    if batch_id:
        # Use JavaScript for guaranteed navigation
        ui.run_javascript(f'window.location.href = "/corrosion/lml/batch/{batch_id}"')
    else:
        ui.notify('Failed to create batch', type='negative')
