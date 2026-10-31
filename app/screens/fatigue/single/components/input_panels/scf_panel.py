# app/screens/fatigue/single/components/input_panels/scf_panel.py
"""SCF input panel component."""

from nicegui import ui
from typing import TYPE_CHECKING, Dict, List

from app.screens.fatigue.shared.collapsible_card import CollapsibleCard

if TYPE_CHECKING:
    from ...state import FatigueSingleState
    from ...handlers import FatigueSingleHandlers


class SCFPanel:
    """
    Stress Concentration Factor input panel.
    
    Two sets of values:
    - Pipe-Pipe SCF (for weld type B)
    - Pipe-Flange SCF (for weld types A and C)
    
    Fields in the inactive tab are marked readonly with visual indication.
    """
    
    def __init__(self, state: 'FatigueSingleState', handlers: 'FatigueSingleHandlers'):
        self.state = state
        self.handlers = handlers
        self._inputs: Dict[str, ui.number] = {}
        
        # For readonly control
        self._pp_inputs: List[ui.number] = []
        self._pf_inputs: List[ui.number] = []
        
        # Status indicators
        self._pp_status = None
        self._pf_status = None
        
        self._card = None
        self._build()
    
    def _build(self):
        """Build the panel UI."""
        session = self.state.session
        scf_pp = session.get_scf_pp()
        scf_pf = session.get_scf_pf()
        
        # Determine initial active weld type for badge
        is_pipe_pipe = session.weld_type == 'B'
        badge = 'Pipe-Pipe' if is_pipe_pipe else 'Pipe-Flange'
        
        with CollapsibleCard(
            'SCF',
            icon='show_chart',
            expanded=self.state.expanded_panels.get('scf', False),
            badge=badge,
            on_toggle=lambda e: self.handlers.on_panel_expand('scf', e)
        ) as self._card:
            
            # Tabs
            with ui.tabs().classes('w-full').props('dense') as tabs:
                pp_tab = ui.tab('Pipe-Pipe', icon='horizontal_rule')
                pf_tab = ui.tab('Pipe-Flange', icon='turn_right')
            
            with ui.tab_panels(tabs, value=pp_tab).classes('w-full'):
                # Pipe-Pipe tab
                with ui.tab_panel(pp_tab).classes('p-0 pt-2'):
                    self._pp_status = ui.label('OK Active - values used in calculation').classes(
                        'text-xs px-2 py-1 rounded bg-green-50 text-green-700 mb-2'
                    )
                    self._build_scf_inputs('pipe_pipe', scf_pp)
                
                # Pipe-Flange tab
                with ui.tab_panel(pf_tab).classes('p-0 pt-2'):
                    self._pf_status = ui.label('Not used for current weld type').classes(
                        'text-xs px-2 py-1 rounded bg-gray-100 text-gray-500 mb-2'
                    )
                    self._build_scf_inputs('pipe_flange', scf_pf)
    
    def _build_scf_inputs(self, weld_type: str, scf):
        """Build SCF inputs for a weld type."""
        inputs_list = self._pp_inputs if weld_type == 'pipe_pipe' else self._pf_inputs
        
        with ui.column().classes('w-full gap-2'):
            # ktm
            with ui.column().classes('w-full gap-1'):
                ui.label('ktm (Membrane)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=scf.ktm,
                    min=1.0, max=5.0, step=0.01,
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_scf_change(wt, 'ktm', e.args))
                self._inputs[f'{weld_type}_ktm'] = inp
                inputs_list.append(inp)
            
            # ktb
            with ui.column().classes('w-full gap-1'):
                ui.label('ktb (Bending)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=scf.ktb,
                    min=1.0, max=5.0, step=0.01,
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_scf_change(wt, 'ktb', e.args))
                self._inputs[f'{weld_type}_ktb'] = inp
                inputs_list.append(inp)
            
            # ksr
            with ui.column().classes('w-full gap-1'):
                ui.label('ksr (Reference Stress)').classes('text-sm font-medium text-gray-600')
                inp = ui.number(
                    value=scf.ksr,
                    min=1.0, max=5.0, step=0.01,
                    format='%.2f'
                ).classes('w-full').props('outlined dense')
                inp.on('update:model-value',
                    lambda e, wt=weld_type: self.handlers.on_scf_change(wt, 'ksr', e.args))
                self._inputs[f'{weld_type}_ksr'] = inp
                inputs_list.append(inp)
    
    def set_active_weld_type(self, is_pipe_pipe: bool):
        """
        Set fields readonly based on which weld type is active.
        
        Args:
            is_pipe_pipe: True if Pipe-Pipe (weld B), False if Pipe-Flange (weld A/C)
        """
        # Update badge
        if self._card:
            self._card.set_badge('Pipe-Pipe' if is_pipe_pipe else 'Pipe-Flange')
        
        # PP fields: editable if is_pipe_pipe, readonly otherwise
        for inp in self._pp_inputs:
            if is_pipe_pipe:
                inp.props(remove='readonly')
                inp.classes(remove='opacity-50')
            else:
                inp.props('readonly')
                inp.classes(add='opacity-50')
        
        # PF fields: editable if NOT is_pipe_pipe, readonly otherwise
        for inp in self._pf_inputs:
            if is_pipe_pipe:
                inp.props('readonly')
                inp.classes(add='opacity-50')
            else:
                inp.props(remove='readonly')
                inp.classes(remove='opacity-50')
        
        # Update status indicators
        if self._pp_status:
            if is_pipe_pipe:
                self._pp_status.text = 'OK Active - values used in calculation'
                self._pp_status.classes(remove='bg-gray-100 text-gray-500', add='bg-green-50 text-green-700')
            else:
                self._pp_status.text = 'Not used for current weld type'
                self._pp_status.classes(remove='bg-green-50 text-green-700', add='bg-gray-100 text-gray-500')
        
        if self._pf_status:
            if is_pipe_pipe:
                self._pf_status.text = 'Not used for current weld type'
                self._pf_status.classes(remove='bg-green-50 text-green-700', add='bg-gray-100 text-gray-500')
            else:
                self._pf_status.text = 'OK Active - values used in calculation'
                self._pf_status.classes(remove='bg-gray-100 text-gray-500', add='bg-green-50 text-green-700')
    
    def refresh(self):
        """Refresh inputs from state."""
        session = self.state.session
        if session is None:
            return
        
        scf_pp = session.get_scf_pp()
        scf_pf = session.get_scf_pf()
        
        if 'pipe_pipe_ktm' in self._inputs:
            self._inputs['pipe_pipe_ktm'].value = scf_pp.ktm
            self._inputs['pipe_pipe_ktb'].value = scf_pp.ktb
            self._inputs['pipe_pipe_ksr'].value = scf_pp.ksr
        
        if 'pipe_flange_ktm' in self._inputs:
            self._inputs['pipe_flange_ktm'].value = scf_pf.ktm
            self._inputs['pipe_flange_ktb'].value = scf_pf.ktb
            self._inputs['pipe_flange_ksr'].value = scf_pf.ksr
