"""
Preview panel component for the corrosion session manager.
Shows detailed preview of selected session/batch/item.
"""

from typing import TYPE_CHECKING, Dict, Any, Callable
from nicegui import ui

from ..helpers import (
    format_date,
    get_batch_status,
    get_session_status,
    get_remaining_life_from_results,
    get_pipe_info_from_inputs,
    parse_json_field,
)
from .skeletons import render_preview_skeleton

if TYPE_CHECKING:
    from app.app_context import AppContext


def render_preview_loading(container) -> None:
    """Render loading state for preview panel."""
    render_preview_skeleton(container)


def update_preview(
    ctx: 'AppContext',
    state: Dict[str, Any],
    on_delete: Callable,
    on_export: Callable,
) -> None:
    """Update the preview panel based on selection."""
    container = state.get('preview_container')
    if not container:
        return
    
    container.clear()
    
    item = state.get('selected_item')
    selected_type = state.get('selected_type')
    is_sessions_tab = state['active_tab'] == 'sessions'
    
    with container:
        if state.get('loading'):
            render_preview_skeleton(container)
        elif not item:
            _build_empty_preview(is_sessions_tab)
        elif selected_type == 'session':
            _build_session_preview(ctx, state, item, on_delete, on_export)
        elif selected_type == 'batch_item':
            _build_batch_item_preview(ctx, state, item, on_delete, on_export)
        else:
            _build_batch_preview(ctx, state, item, on_delete, on_export)


def _build_empty_preview(is_sessions_tab: bool) -> None:
    """Build empty state for preview panel."""
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full items-center py-8 gap-2'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide mb-4')
            ui.icon('touch_app', size='md').classes('text-gray-300')
            entity = 'session' if is_sessions_tab else 'batch or item'
            ui.label(f'Select a {entity}').classes('text-sm text-gray-500')
            ui.label('to see details').classes('text-xs text-gray-400')


def _build_session_preview(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    on_delete: Callable,
    on_export: Callable,
) -> None:
    """Build session preview."""
    name = item.get('name') or 'Unnamed'
    item_id = item.get('id')
    created = item.get('created_at')
    from_batch = bool(item.get('source_batch_item_id'))
    dataset_id = item.get('dataset_id')
    
    # Get status
    status, status_label, _, _ = get_session_status(item)
    status_config = {
        'complete': ('bg-green-100', 'text-green-700'),
        'stale': ('bg-amber-100', 'text-amber-700'),
        'pending': ('bg-gray-100', 'text-gray-600'),
    }
    status_bg, status_text = status_config.get(status, status_config['pending'])
    
    # Get pipe info
    pipe_type, tube_type = get_pipe_info_from_inputs(item.get('current_inputs'))
    
    # Get grid info
    grid_info = None
    filename = None
    if dataset_id:
        try:
            dataset = ctx.datasets.get(dataset_id)
            if dataset:
                if hasattr(dataset, 'df'):
                    # column 0 is the Position label, not a measurement
                    rows, cols = dataset.df.shape
                    grid_info = f'{rows} × {cols - 1}'
                if hasattr(dataset, 'source_filename'):
                    filename = dataset.source_filename
        except:
            pass
    
    # Get results
    results = parse_json_field(item.get('current_results'))
    remaining_life = get_remaining_life_from_results(results)
    results_breakdown = _get_results_breakdown(results)
    has_sensitivity = bool(results.get('min_rl_cf_bottom_sens_years') or results.get('min_rl_cf_top_sens_years'))
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
                    ui.icon('grid_on', size='sm').classes('text-indigo-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
                    ui.label('Session').classes('text-xs text-gray-500')
            
            # Status badges
            with ui.row().classes('items-center gap-2'):
                ui.label(status_label or 'Pending').classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
                if has_sensitivity:
                    ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
            # Pipe type
            if pipe_type:
                with ui.row().classes('w-full items-center gap-2'):
                    ui.icon('settings', size='xs').classes('text-gray-400')
                    label = f'{pipe_type} ({tube_type.capitalize()})' if tube_type else pipe_type
                    ui.label(label).classes('text-sm text-gray-700 font-medium')
            
            # Grid info
            if grid_info:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
                        ui.label('grid').classes('text-sm text-gray-500')
                    
                    if filename:
                        with ui.row().classes('w-full items-center gap-2'):
                            ui.icon('insert_drive_file', size='xs').classes('text-gray-400')
                            ui.label(filename).classes('text-xs text-gray-600 truncate')
            
            # Results
            if status == 'complete' and remaining_life is not None:
                ui.separator()
                _build_results_section(remaining_life, results_breakdown, has_sensitivity)
            
            # Stale warning
            if status == 'stale':
                with ui.row().classes('w-full items-center gap-2 p-2 bg-amber-50 rounded'):
                    ui.icon('warning', size='xs').classes('text-amber-600')
                    ui.label('Inputs changed since calculation').classes('text-xs text-amber-700')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(format_date(created) or '-').classes('text-xs text-gray-700')
                
                if from_batch:
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label('Source').classes('text-xs text-gray-500')
                        ui.label('From Batch').classes('text-xs text-purple-600')
    
    # Actions
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: ui.navigate.to(f'/corrosion/lml/session/{item_id}/calc')) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: on_export(item, 'session')) \
            .props('outline').tooltip('Export Session')
        
        ui.button(icon='delete', on_click=lambda: on_delete(item, 'session')) \
            .props('outline color=negative')


def _build_batch_preview(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    on_delete: Callable,
    on_export: Callable,
) -> None:
    """Build batch preview."""
    name = item.get('name') or 'Unnamed'
    item_id = item.get('id')
    created = item.get('created_at')
    
    total = item.get('total_files', 0)
    completed = item.get('completed', 0) or item.get('complete_files', 0)
    errors = item.get('errors', 0) or item.get('error_files', 0)
    pending = item.get('pending', 0)
    
    status = get_batch_status(item)
    status_config = {
        'complete': ('bg-green-100', 'text-green-700', 'Complete'),
        'in_progress': ('bg-amber-100', 'text-amber-700', 'In Progress'),
        'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
    }
    status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-green-100 flex-shrink-0'):
                    ui.icon('batch_prediction', size='sm').classes('text-green-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0'):
                    ui.label(name).classes('font-semibold text-gray-800 truncate').tooltip(name)
                    ui.label('Batch').classes('text-xs text-gray-500')
            
            # Status
            ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
            
            ui.separator()
            
            # Progress
            with ui.column().classes('w-full gap-2'):
                ui.label('Progress').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                
                with ui.row().classes('w-full items-baseline gap-1'):
                    ui.label(str(completed)).classes('text-2xl font-bold text-primary')
                    ui.label(f'/ {total} files').classes('text-sm text-gray-500')
                
                if total > 0:
                    pct = int((completed / total) * 100)
                    with ui.column().classes('w-full gap-1'):
                        with ui.element('div').classes('w-full h-2 bg-gray-200 rounded-full overflow-hidden'):
                            ui.element('div').classes('h-full bg-primary rounded-full').style(f'width: {pct}%;')
                        ui.label(f'{pct}% complete').classes('text-xs text-gray-500')
                
                # Breakdown
                with ui.row().classes('w-full gap-4 mt-2'):
                    with ui.row().classes('items-center gap-1'):
                        ui.element('div').classes('w-2 h-2 rounded-full bg-green-500')
                        ui.label(f'{completed} complete').classes('text-xs text-gray-600')
                    
                    if pending > 0:
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-gray-300')
                            ui.label(f'{pending} pending').classes('text-xs text-gray-600')
                    
                    if errors > 0:
                        with ui.row().classes('items-center gap-1'):
                            ui.element('div').classes('w-2 h-2 rounded-full bg-red-500')
                            ui.label(f'{errors} errors').classes('text-xs text-red-600')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(format_date(created) or '-').classes('text-xs text-gray-700')
    
    # Actions
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=lambda: ui.navigate.to(f'/corrosion/lml/batch/{item_id}')) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: on_export(item, 'batch')) \
            .props('outline').tooltip('Export Batch')
        
        ui.button(icon='delete', on_click=lambda: on_delete(item, 'batch')) \
            .props('outline color=negative')


def _build_batch_item_preview(
    ctx: 'AppContext',
    state: Dict[str, Any],
    item: dict,
    on_delete: Callable,
    on_export: Callable,
) -> None:
    """Build batch item preview."""
    filename = item.get('filename', 'Unknown')
    status = item.get('status', 'pending')
    batch_id = item.get('_batch_id')
    item_id = item.get('id')
    error_msg = item.get('error_message')
    created = item.get('created_at')
    completed_at = item.get('completed_at')
    dataset_id = item.get('dataset_id')
    
    # Get pipe type
    inputs = parse_json_field(item.get('inputs'))
    pipe_type = inputs.get('pipe_type')
    
    # Get grid info
    grid_info = None
    if dataset_id:
        try:
            dataset = ctx.datasets.get(dataset_id)
            if dataset and hasattr(dataset, 'df'):
                # column 0 is the Position label, not a measurement
                rows, cols = dataset.df.shape
                grid_info = f'{rows} × {cols - 1}'
        except:
            pass
    
    # Get results
    results_summary = parse_json_field(item.get('results_summary'))
    remaining_life = results_summary.get('min_rl')
    results_breakdown = {
        'Collapse': results_summary.get('collapse_rl'),
        'Burst': results_summary.get('burst_rl'),
        'CF Bottom': results_summary.get('cf_bottom_rl'),
        'CF Top': results_summary.get('cf_top_rl'),
    }
    
    cf_bottom_sens = results_summary.get('cf_bottom_sens_rl')
    cf_top_sens = results_summary.get('cf_top_sens_rl')
    has_sensitivity = cf_bottom_sens is not None or cf_top_sens is not None
    
    if has_sensitivity:
        results_breakdown['CF Bottom (Sens)'] = cf_bottom_sens
        results_breakdown['CF Top (Sens)'] = cf_top_sens
    
    status_config = {
        'complete': ('bg-green-100', 'text-green-700', 'Complete'),
        'error': ('bg-red-100', 'text-red-700', 'Error'),
        'processing': ('bg-blue-100', 'text-blue-700', 'Processing'),
        'pending': ('bg-gray-100', 'text-gray-600', 'Pending'),
    }
    status_bg, status_text, status_label = status_config.get(status, status_config['pending'])
    
    with ui.card().classes('w-full').props('flat bordered'):
        with ui.column().classes('w-full p-3 gap-3'):
            ui.label('Preview').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
            
            # Header
            with ui.row().classes('w-full items-start gap-3 flex-nowrap'):
                with ui.element('div').classes('w-10 h-10 rounded-lg flex items-center justify-center bg-indigo-100 flex-shrink-0'):
                    ui.icon('description', size='sm').classes('text-indigo-600')
                
                with ui.column().classes('flex-grow gap-0 min-w-0 overflow-hidden'):
                    ui.label(filename).classes('font-semibold text-gray-800 truncate').tooltip(filename)
                    ui.label('Batch Item').classes('text-xs text-gray-500')
            
            # Status badges
            with ui.row().classes('items-center gap-2'):
                ui.label(status_label).classes(f'text-xs font-medium px-2 py-1 rounded-full {status_bg} {status_text}')
                if has_sensitivity:
                    ui.label('+ Sensitivity').classes('text-xs font-medium px-2 py-1 rounded-full bg-purple-100 text-purple-700')
            
            # Pipe type
            if pipe_type:
                with ui.row().classes('w-full items-center gap-2'):
                    ui.icon('settings', size='xs').classes('text-gray-400')
                    ui.label(pipe_type).classes('text-sm text-gray-700 font-medium')
            
            # Grid info
            if grid_info:
                ui.separator()
                with ui.column().classes('w-full gap-2'):
                    ui.label('Grid Data').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
                    with ui.row().classes('w-full items-baseline gap-1'):
                        ui.label(grid_info).classes('text-xl font-bold text-indigo-600')
                        ui.label('grid').classes('text-sm text-gray-500')
            
            # Results
            if status == 'complete' and remaining_life is not None:
                ui.separator()
                _build_results_section(remaining_life, results_breakdown, has_sensitivity)
            
            # Error message
            if status == 'error' and error_msg:
                ui.separator()
                with ui.row().classes('w-full items-start gap-2 p-2 bg-red-50 rounded'):
                    ui.icon('error', size='xs').classes('text-red-600 mt-0.5')
                    ui.label(error_msg).classes('text-xs text-red-700')
            
            ui.separator()
            
            # Details
            with ui.column().classes('w-full gap-1'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Created').classes('text-xs text-gray-500')
                    ui.label(format_date(created) or '-').classes('text-xs text-gray-700')
                
                if completed_at:
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label('Completed').classes('text-xs text-gray-500')
                        ui.label(format_date(completed_at) or '-').classes('text-xs text-gray-700')
    
    # Actions
    def open_item():
        try:
            session_id = ctx.batch_service.open_batch_item_in_session(batch_id, item_id)
            ui.navigate.to(f'/corrosion/lml/session/{session_id}/calc')
        except Exception as e:
            ui.notify(f'Failed to open item: {e}', type='negative')
    
    with ui.row().classes('w-full gap-2 mt-3'):
        ui.button('Open', icon='open_in_new', on_click=open_item) \
            .props('unelevated color=primary').classes('flex-grow')
        
        ui.button(icon='download', on_click=lambda: on_export(item, 'batch_item')) \
            .props('outline').tooltip('Export Item')
        
        ui.button(icon='delete', on_click=lambda: on_delete(item, 'batch_item')) \
            .props('outline color=negative').tooltip('Remove from Batch')


def _build_results_section(
    remaining_life: float,
    breakdown: dict,
    has_sensitivity: bool,
) -> None:
    """Build results section with breakdown."""
    with ui.column().classes('w-full gap-2'):
        ui.label('Results').classes('text-xs font-semibold text-gray-500 uppercase tracking-wide')
        
        # Main remaining life
        with ui.row().classes('w-full items-baseline gap-1'):
            ui.label(f'{remaining_life:.1f}').classes('text-2xl font-bold text-green-600')
            ui.label('years min').classes('text-sm text-gray-500')
        
        # Breakdown
        with ui.column().classes('w-full gap-1 mt-2'):
            for label, value in breakdown.items():
                if value is not None:
                    is_sens = 'Sens' in label
                    with ui.row().classes('w-full items-center justify-between'):
                        ui.label(label).classes(f'text-xs {"text-purple-600" if is_sens else "text-gray-500"}')
                        ui.label(f'{value:.0f}y').classes(f'text-xs font-medium {"text-purple-700" if is_sens else "text-gray-700"}')


def _get_results_breakdown(results: dict) -> dict:
    """Extract results breakdown from results data."""
    return {
        'Collapse': results.get('ep_remaining_life_years'),
        'Burst': results.get('ip_remaining_life_years'),
        'CF Bottom': results.get('min_rl_cf_bottom_years'),
        'CF Top': results.get('min_rl_cf_top_years'),
        'CF Bottom (Sens)': results.get('min_rl_cf_bottom_sens_years'),
        'CF Top (Sens)': results.get('min_rl_cf_top_sens_years'),
    }