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
                with ui.column().classes('w-full pb-3 gap-3'):
                    
                    summary = ResultsSummary(state, handlers)
                    state.components['summary'] = summary

                    progress_panel = ProgressPanel(state, handlers)
                    state.components['progress_panel'] = progress_panel

                    settings_panel = SettingsPanel(state, handlers)
                    state.components['settings_panel'] = settings_panel
                    
                    ui.separator()
                    
                    _build_import_section(state, handlers)
            
            with ui.column().classes('flex-grow h-full overflow-hidden').style('min-width: 0'):
                sessions_table = SessionsTable(state, handlers)
                state.components['sessions_table'] = sessions_table
            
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
