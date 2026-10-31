# app/components/command_palette.py
from nicegui import ui

def install_command_palette():
    dlg = ui.dialog().props('persistent').classes('w-[520px]')
    with dlg, ui.card().classes('w-full'):
        search = ui.input(placeholder='Type a command… e.g., "Go calc", "Export", "Fit columns"').props('autofocus clearable').classes('w-full')
        with ui.column().classes('w-full'):
            grid = ui.aggrid({
                'rowData': [
                    {'cmd':'Go to Grid','hint':'Navigate to data grid','route':'/'},
                    {'cmd':'Go to Calculations','hint':'Open calculation form','route':'/calc'},
                    {'cmd':'Fit headers','hint':'Auto-size columns to header','action':'fit'},
                    {'cmd':'Export Excel','hint':'Download edited dataset','action':'export'},
                ],
                'columnDefs': [
                    {'field':'cmd','headerName':'Command','flex':1},
                    {'field':'hint','headerName':'', 'flex':1},
                ],
                'domLayout':'autoHeight',
                'headerHeight':0,
                'rowSelection':'single',
            }).classes('w-full')

    # wiring
    def open_palette():
        dlg.open()
        ui.run_javascript("setTimeout(()=>document.querySelector('input[placeholder=\"Type a command… e.g., \\\"Go calc\\\", \\\"Export\\\", \\\"Fit columns\\\"\"]').focus(), 0)")

    def close_palette():
        dlg.close()

    # keyboard shortcut
    ui.run_javascript("""
      window.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
          e.preventDefault();
          window.pywebview?.api?.open_palette?.(); // ignored if absent
          const el = document.querySelector('button[aria-label="open-palette"]'); if (el) el.click();
        }
      });
    """)

    # small invisible trigger only used from JS
    ui.button(on_click=open_palette).props('aria-label=open-palette').classes('hidden')

    # expose actions to screens (they can set handlers via JS)
    return {
        'open': open_palette,
        'close': close_palette,
        'grid': grid,
        'search': search,
    }
