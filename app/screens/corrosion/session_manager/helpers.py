"""
Utility functions for the corrosion session manager.
"""

from datetime import datetime
from typing import Any, Dict, Optional
import json


def get_batch_status(item: Dict[str, Any]) -> str:
    """Get batch status based on completion."""
    total = item.get('total_files', 0)
    completed = item.get('completed', 0) or item.get('complete_files', 0)
    if total > 0:
        if completed == total:
            return 'complete'
        elif completed > 0:
            return 'in_progress'
    return 'pending'


def format_date(date: Any) -> str:
    """Format date to YYYY-MM-DD string."""
    if not date:
        return ''
    if isinstance(date, str):
        return date[:10]
    if hasattr(date, 'strftime'):
        return date.strftime('%Y-%m-%d')
    return str(date)[:10]


def format_relative_date(date: Any) -> str:
    """Format date as relative (Today, Yesterday, 3d ago, etc.)."""
    if not date:
        return ''
    try:
        if isinstance(date, str):
            date = datetime.fromisoformat(date.replace('Z', '+00:00'))
        now = datetime.now()
        if hasattr(date, 'replace'):
            date = date.replace(tzinfo=None)
        diff = now - date
        if diff.days == 0:
            return 'Today'
        elif diff.days == 1:
            return 'Yesterday'
        elif diff.days < 7:
            return f'{diff.days}d ago'
        else:
            return date.strftime('%b %d')
    except:
        return format_date(date)


def parse_json_field(data: Any) -> Dict[str, Any]:
    """Safely parse a JSON field that might be a string or dict."""
    if data is None:
        return {}
    if isinstance(data, dict):
        return data
    if isinstance(data, str):
        try:
            return json.loads(data)
        except:
            return {}
    return {}


def get_session_status(item: Dict[str, Any]) -> tuple:
    """
    Get session status info.
    Returns: (status_key, status_label, dot_color, text_color)
    """
    has_results = bool(item.get('current_results'))
    needs_recalc = item.get('needs_recalc', False)
    
    if has_results and not needs_recalc:
        return ('complete', 'Calculated', 'bg-green-500', 'text-green-600')
    elif needs_recalc:
        return ('stale', 'Needs Recalc', 'bg-amber-500', 'text-amber-600')
    else:
        return ('pending', None, 'bg-gray-300', 'text-gray-500')


def get_remaining_life_from_results(results_data: Any) -> Optional[float]:
    """Extract minimum remaining life from results data."""
    results = parse_json_field(results_data)
    if not results:
        return None
    
    # Try summary first
    summary = results.get('summary', {})
    if isinstance(summary, dict):
        rl = summary.get('min_remaining_life') or summary.get('min_rl')
        if rl is not None:
            return rl
    
    # Try direct fields
    rl = results.get('min_remaining_life') or results.get('min_rl')
    if rl is not None:
        return rl
    
    # Try individual analysis fields
    values = []
    for key in ['ep_remaining_life_years', 'ip_remaining_life_years',
                'min_rl_cf_bottom_years', 'min_rl_cf_top_years',
                'min_rl_cf_bottom_sens_years', 'min_rl_cf_top_sens_years']:
        val = results.get(key)
        if val is not None and isinstance(val, (int, float)):
            values.append(val)
    
    return min(values) if values else None


def get_pipe_info_from_inputs(inputs_data: Any) -> tuple:
    """
    Extract pipe type and tube type from inputs.
    Returns: (pipe_type, tube_type)
    """
    inputs = parse_json_field(inputs_data)
    if not inputs:
        return (None, None)
    
    pipe_type = inputs.get('pipe_type')
    tube_type = None
    
    # Only show tube type if pipe_type is Main Tube
    if pipe_type and 'main' in pipe_type.lower():
        tube_type = inputs.get('config_base_joint')
    
    return (pipe_type, tube_type)