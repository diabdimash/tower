


# # app/screens/fatigue/batch/components/settings_panel.py
# """Settings panel with histogram selector and compact preset manager."""

# import json
# import logging
# from typing import TYPE_CHECKING, Dict, Any, Optional

# from nicegui import ui

# if TYPE_CHECKING:
#     from ..state import FatigueBatchState
#     from ..handlers import FatigueBatchHandlers

# from app.services.fatigue.types import Environment, CathodicProtection, BS7910Version

# logger = logging.getLogger(__name__)


# # ===========================================================================
# # ALL PRESET FIELDS - Matches single mode exactly
# # ===========================================================================

# # Organized by category for dialog tabs
# # FIELD_CATEGORIES = [
# #     ('Geometry', [
# #         ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
# #         ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
# #     ]),
# #     ('Material', [
# #         ('_header_pp', 'Pipe-Pipe (Weld B)', None),  # Header marker
# #         ('pp_yield_mpa', 'Yield Strength σy', 'MPa'),
# #         ('pp_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
# #         ('pp_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
# #         ('pp_poisson_ratio', "Poisson's Ratio ν", ''),
# #         ('pp_ctod_mm', 'CTOD δmat', 'mm'),
# #         ('_header_pf', 'Pipe-Flange (Weld A/C)', None),  # Header marker
# #         ('pf_yield_mpa', 'Yield Strength σy', 'MPa'),
# #         ('pf_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
# #         ('pf_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
# #         ('pf_poisson_ratio', "Poisson's Ratio ν", ''),
# #         ('pf_ctod_mm', 'CTOD δmat', 'mm'),
# #     ]),
# #     ('SCF', [
# #         ('_header_pp', 'Pipe-Pipe (Weld B)', None),
# #         ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
# #         ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
# #         ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
# #         ('_header_pf', 'Pipe-Flange (Weld A/C)', None),
# #         ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
# #         ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
# #         ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
# #     ]),
# #     ('Environment', [
# #         ('environment', 'Environment Type', 'select'),
# #         ('in_weld', 'Crack in Weld HAZ', 'switch'),
# #         ('cathodic_protection', 'Cathodic Protection', 'select'),
# #         ('water_depth_ft', 'Water Depth', 'ft'),
# #     ]),
# #     ('Analysis', [
# #         ('_header_control', 'Analysis Control', None),
# #         ('max_years', 'Maximum Years', 'years'),
# #         ('n_increments', 'Increments per Bin', ''),
# #         ('n_blocks', 'Blocks per Year', ''),
# #         ('bs7910_version', 'BS7910 Version', 'select'),
# #         ('_header_loading', 'Reference Loads', None),
# #         ('ref_membrane_ratio_pp', 'Pm/σy Ratio (Pipe-Pipe)', ''),
# #         ('ref_membrane_ratio_pf', 'Pm/σy Ratio (Pipe-Flange)', ''),
# #         ('ref_bending_ratio', 'Pb/σy Ratio', ''),
# #         ('_header_weld', 'Weld Geometry', None),
# #         ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
# #         ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
# #         ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
# #     ]),
# # ]

# FIELD_CATEGORIES = [
#     ('Geometry', [
#         ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
#         ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
#     ]),
#     ('Material', [
#         ('_header_pp', 'Pipe-Pipe (Weld B)', None),
#         ('pp_yield_mpa', 'Yield Strength σy', 'MPa'),
#         ('pp_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
#         ('pp_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
#         ('pp_poisson_ratio', "Poisson's Ratio ν", ''),
#         ('pp_ctod_mm', 'CTOD δmat', 'mm'),
#         ('_header_pf', 'Pipe-Flange (Weld A/C)', None),
#         ('pf_yield_mpa', 'Yield Strength σy', 'MPa'),
#         ('pf_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
#         ('pf_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
#         ('pf_poisson_ratio', "Poisson's Ratio ν", ''),
#         ('pf_ctod_mm', 'CTOD δmat', 'mm'),
#     ]),
#     ('SCF', [
#         ('_header_pp', 'Pipe-Pipe (Weld B)', None),
#         ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
#         ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
#         ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
#         ('_header_pf', 'Pipe-Flange (Weld A/C)', None),
#         ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
#         ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
#         ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
#     ]),
#     ('Weld & Loading', [
#         ('_header_weld', 'Weld Geometry', None),
#         ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
#         ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
#         ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
#         ('_header_loading', 'Reference Loads', None),
#         ('ref_membrane_ratio_pp', 'Pm/σy Ratio (Pipe-Pipe)', ''),
#         ('ref_membrane_ratio_pf', 'Pm/σy Ratio (Pipe-Flange)', ''),
#         ('ref_bending_ratio', 'Pb/σy Ratio', ''),
#         ('_header_fad', 'FAD Constants', None),
#         ('primary_membrane_mpa', 'Primary Membrane (Pm₀)', 'MPa'),
#         ('primary_bending_mpa', 'Primary Bending (Pb₀)', 'MPa'),
#         ('km_misalignment', 'Misalignment Factor (km)', ''),
#     ]),
#     ('Environment', [
#         ('environment', 'Environment Type', 'select'),
#         ('in_weld', 'Crack in Weld HAZ', 'switch'),
#         ('cathodic_protection', 'Cathodic Protection', 'select'),
#         # REMOVED: water_depth_ft - this is a batch setting, not a preset setting
#     ]),
#     ('Analysis', [
#         ('_header_control', 'Analysis Control', None),
#         ('max_years', 'Maximum Years', 'years'),
#         ('n_increments', 'Increments per Bin', ''),
#         ('n_blocks', 'Blocks per Year', ''),
#         ('bs7910_version', 'BS7910 Version', 'select'),
#         ('_header_paris', 'Paris Law (leave blank for auto)', None),
#         ('paris_C1', 'C₁ Coefficient', ''),
#         ('paris_m1', 'm₁ Exponent', ''),
#         ('paris_C2', 'C₂ Coefficient', ''),
#         ('paris_m2', 'm₂ Exponent', ''),
#         ('paris_delta_K_th', 'ΔK Threshold', 'MPa√m'),
#         ('paris_delta_K_trans', 'ΔK Transition', 'MPa√m'),
#     ]),
# ]

# # Field metadata
# FIELD_META = {
#     'outer_diameter_mm': {'default': 546.1, 'fmt': '%.2f'},
#     'wall_thickness_mm': {'default': 25.4, 'fmt': '%.2f'},
#     'pp_yield_mpa': {'default': 555, 'fmt': '%.0f'},
#     'pp_ultimate_mpa': {'default': 625, 'fmt': '%.0f'},
#     'pp_elastic_modulus_mpa': {'default': 207000, 'fmt': '%.0f'},
#     'pp_poisson_ratio': {'default': 0.3, 'fmt': '%.2f'},
#     'pp_ctod_mm': {'default': 0.254, 'fmt': '%.3f'},
#     'pf_yield_mpa': {'default': 529, 'fmt': '%.0f'},
#     'pf_ultimate_mpa': {'default': 691, 'fmt': '%.0f'},
#     'pf_elastic_modulus_mpa': {'default': 207000, 'fmt': '%.0f'},
#     'pf_poisson_ratio': {'default': 0.3, 'fmt': '%.2f'},
#     'pf_ctod_mm': {'default': 0.254, 'fmt': '%.3f'},
#     'scf_pp_ktm': {'default': 1.1, 'fmt': '%.2f'},
#     'scf_pp_ktb': {'default': 1.0, 'fmt': '%.2f'},
#     'scf_pp_ksr': {'default': 1.1, 'fmt': '%.2f'},
#     'scf_pf_ktm': {'default': 1.1, 'fmt': '%.2f'},
#     'scf_pf_ktb': {'default': 1.0, 'fmt': '%.2f'},
#     'scf_pf_ksr': {'default': 1.1, 'fmt': '%.2f'},
#     'weld_attachment_length_mm': {'default': 10.0, 'fmt': '%.1f'},
#     'weld_hi_low_mm': {'default': 1.0, 'fmt': '%.1f'},
#     'weld_wt_tolerance_percent': {'default': 0.0, 'fmt': '%.1f'},
#     'environment': {'default': 'MARINE', 'type': 'select', 'options': {e.value: e.value for e in Environment}},
#     'in_weld': {'default': True, 'type': 'switch'},
#     'cathodic_protection': {'default': '-850', 'type': 'select', 'options': {cp.value: cp.value for cp in CathodicProtection}},
#     'ref_membrane_ratio_pp': {'default': 0.80, 'fmt': '%.2f'},
#     'ref_membrane_ratio_pf': {'default': 0.67, 'fmt': '%.2f'},
#     'ref_bending_ratio': {'default': 0.0, 'fmt': '%.2f'},
#     'max_years': {'default': 60, 'fmt': '%.0f'},
#     'n_increments': {'default': 1, 'fmt': '%.0f'},
#     'n_blocks': {'default': 1, 'fmt': '%.0f'},
#     'bs7910_version': {'default': 2015, 'type': 'select', 'options': {v.value: str(v.value) for v in BS7910Version}},
#     # 'water_depth_ft': {'default': 5000, 'fmt': '%.0f'},
#     # FAD Constants
#     'primary_membrane_mpa': {'default': None, 'fmt': '%.1f'},
#     'primary_bending_mpa': {'default': None, 'fmt': '%.1f'},
#     'km_misalignment': {'default': None, 'fmt': '%.3f'},
    
#     # Paris Law (None = derive from environment)
#     'paris_C1': {'default': None, 'fmt': '%.2e'},
#     'paris_m1': {'default': None, 'fmt': '%.2f'},
#     'paris_C2': {'default': None, 'fmt': '%.2e'},
#     'paris_m2': {'default': None, 'fmt': '%.2f'},
#     'paris_delta_K_th': {'default': None, 'fmt': '%.2f'},
#     'paris_delta_K_trans': {'default': None, 'fmt': '%.2f'},
# }

# PRESET_DEFAULTS = {k: v['default'] for k, v in FIELD_META.items()}

# class SettingsPanel:
#     """
#     Settings panel with histogram selector and compact preset manager.
    
#     Layout:
#     - Histogram section (always visible, critical)
#     - Preset Manager: dropdown + action buttons
#     """
    
#     def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
#         self.state = state
#         self.handlers = handlers
#         self._inputs = {}
#         self._container = None
#         self._preset_select = None
#         self._build()
    
#     def _build(self):
#         self._container = ui.column().classes('w-full')
#         self._rebuild()
    
#     def _rebuild(self):
#         self._container.clear()
#         self._inputs.clear()
        
#         with self._container:
#             # ===============================================================
#             # HISTOGRAM SECTION (Critical - always visible)
#             # ===============================================================
#             with ui.card().classes('w-full').props('flat bordered'):
#                 with ui.row().classes('w-full items-center justify-between'):
#                     ui.label('Histogram').classes('font-bold text-sm')
                    
#                     if self.state.histogram_path:
#                         ui.icon('check_circle', color='positive', size='xs')
#                     else:
#                         ui.icon('warning', color='warning', size='xs')
                
#                 with ui.row().classes('w-full gap-1 mt-2'):
#                     self._inputs['histogram_path'] = ui.input(
#                         placeholder='Select histogram folder...',
#                         value=self.state.histogram_path or ''
#                     ).classes('flex-grow').props('dense')
#                     self._inputs['histogram_path'].on(
#                         'update:model-value',
#                         lambda e: self._on_histogram_change(e.args)
#                     )
                    
#                     ui.button(icon='folder_open', on_click=self._browse_histogram).props('flat dense')
                
#                 with ui.row().classes('w-full items-center gap-2 mt-2'):
#                     ui.label('Water Depth:').classes('text-xs text-gray-500')
#                     self._inputs['water_depth'] = ui.number(
#                         value=self.state.shared_defaults.get('water_depth_ft', 5000),
#                         suffix='ft',
#                         min=0,
#                         step=100
#                     ).classes('w-24').props('dense')
#                     self._inputs['water_depth'].on(
#                         'update:model-value',
#                         lambda e: self.handlers.on_shared_setting_change('water_depth_ft', e.args)
#                     )
            
#             # ===============================================================
#             # PRESET MANAGER (Compact)
#             # ===============================================================
#             with ui.card().classes('w-full mt-2').props('flat bordered'):
#                 ui.label('Presets').classes('font-bold text-sm mb-2')
                
#                 presets = self.handlers.get_presets()
#                 preset_options = {p['id']: p['name'] for p in presets}
                
#                 # Dropdown on its own row
#                 self._preset_select = ui.select(
#                     options=preset_options,
#                     label='Select Preset',
#                     value=None
#                 ).classes('w-full').props('dense clearable')
                
#                 # Action buttons row
#                 with ui.row().classes('w-full justify-start gap-1 mt-2'):
#                     ui.button(icon='visibility', on_click=self._view_selected).props(
#                         'flat dense round'
#                     ).tooltip('View Details')
                    
#                     ui.button(icon='edit', on_click=self._edit_selected).props(
#                         'flat dense round'
#                     ).tooltip('Edit Preset')
                    
#                     ui.button(icon='delete', on_click=self._delete_selected).props(
#                         'flat dense round color=negative'
#                     ).tooltip('Delete Preset')
                
#                 # Create new button
#                 ui.button('Create New Preset', icon='add',
#                         on_click=self._show_create_dialog
#                 ).props('flat dense color=primary').classes('w-full mt-2')
    
    
    
#     def _get_selected_preset(self) -> Optional[Dict[str, Any]]:
#         """Get the currently selected preset data."""
#         # Read directly from the select widget instead of stored variable
#         preset_id = self._preset_select.value if self._preset_select else None
        
#         if not preset_id:
#             return None
        
#         presets = self.handlers.get_presets()
#         for p in presets:
#             if p['id'] == preset_id:
#                 return p
#         return None
    
#     def _view_selected(self):
#         """View the selected preset."""
#         preset = self._get_selected_preset()
#         if not preset:
#             ui.notify('Select a preset first', type='info')
#             return
#         self._show_view_dialog(preset)
    
#     def _edit_selected(self):
#         """Edit the selected preset."""
#         preset = self._get_selected_preset()
#         if not preset:
#             ui.notify('Select a preset first', type='info')
#             return
#         if preset.get('is_default'):
#             ui.notify('Cannot edit default presets', type='warning')
#             return
#         self._show_edit_dialog(preset)
    
#     def _delete_selected(self):
#         """Delete the selected preset."""
#         preset = self._get_selected_preset()
#         if not preset:
#             ui.notify('Select a preset first', type='info')
#             return
#         if preset.get('is_default'):
#             ui.notify('Cannot delete default presets', type='warning')
#             return
#         self._confirm_delete(preset['id'], preset['name'])
    
#     def _browse_histogram(self):
#         """Open folder browser for histogram path."""
#         try:
#             import tkinter as tk
#             from tkinter import filedialog
            
#             root = tk.Tk()
#             root.withdraw()
#             root.attributes('-topmost', True)
            
#             initial_dir = self.state.histogram_path or '.'
#             folder = filedialog.askdirectory(
#                 title='Select Histogram Dataset Folder',
#                 initialdir=initial_dir
#             )
            
#             root.destroy()
            
#             if folder:
#                 self._inputs['histogram_path'].value = folder
#                 self._on_histogram_change(folder)
                
#         except Exception as e:
#             ui.notify(f"Browse failed: {e}", type='warning')
    
#     def _on_histogram_change(self, path):
#         """Handle histogram path change."""
#         if isinstance(path, (list, tuple)):
#             path = path[0] if path else ''
#         self.handlers.on_histogram_path_change(path)
    
#     # =======================================================================
#     # VIEW DIALOG
#     # =======================================================================
    
#     # def _show_view_dialog(self, preset: Dict[str, Any]):
#     #     """Show read-only view of preset values."""
#     #     config = self._get_full_config(preset)
        
#     #     with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]'):
#     #         # Header
#     #         with ui.row().classes('w-full items-center justify-between mb-4'):
#     #             with ui.row().classes('items-center gap-2'):
#     #                 ui.label(preset['name']).classes('text-xl font-bold')
#     #                 if preset.get('is_default'):
#     #                     ui.badge('Default', color='blue').props('outline')
#     #             ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#     #         if preset.get('description'):
#     #             ui.label(preset['description']).classes('text-sm text-gray-500 mb-2')
            
#     #         ui.separator()
            
#     #         # Tabs with proper arrows
#     #         with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
#     #             tab_geo = ui.tab('Geometry', icon='straighten')
#     #             tab_mat = ui.tab('Material', icon='science')
#     #             tab_scf = ui.tab('SCF', icon='show_chart')
#     #             tab_env = ui.tab('Environment', icon='water_drop')
#     #             tab_analysis = ui.tab('Analysis', icon='tune')
            
#     #         with ui.tab_panels(tabs, value=tab_geo).classes('w-full').style('min-height: 350px'):
#     #             # ===========================================================
#     #             # GEOMETRY TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_geo):
#     #                 self._build_view_fields(config, [
#     #                     ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
#     #                     ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
#     #                 ])
                
#     #             # ===========================================================
#     #             # MATERIAL TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_mat):
#     #                 with ui.column().classes('w-full gap-0'):
#     #                     self._build_section_header('Pipe-Pipe (Weld B)')
#     #                     self._build_view_fields(config, [
#     #                         ('pp_yield_mpa', 'Yield Strength (σy)', 'MPa'),
#     #                         ('pp_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
#     #                         ('pp_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
#     #                         ('pp_poisson_ratio', "Poisson's Ratio (ν)", ''),
#     #                         ('pp_ctod_mm', 'CTOD (δmat)', 'mm'),
#     #                     ])
                        
#     #                     self._build_section_header('Pipe-Flange (Weld A/C)')
#     #                     self._build_view_fields(config, [
#     #                         ('pf_yield_mpa', 'Yield Strength (σy)', 'MPa'),
#     #                         ('pf_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
#     #                         ('pf_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
#     #                         ('pf_poisson_ratio', "Poisson's Ratio (ν)", ''),
#     #                         ('pf_ctod_mm', 'CTOD (δmat)', 'mm'),
#     #                     ])
                
#     #             # ===========================================================
#     #             # SCF TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_scf):
#     #                 with ui.column().classes('w-full gap-0'):
#     #                     self._build_section_header('Pipe-Pipe (Weld B)')
#     #                     self._build_view_fields(config, [
#     #                         ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
#     #                         ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
#     #                         ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
#     #                     ])
                        
#     #                     self._build_section_header('Pipe-Flange (Weld A/C)')
#     #                     self._build_view_fields(config, [
#     #                         ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
#     #                         ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
#     #                         ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
#     #                     ])
                
#     #             # ===========================================================
#     #             # ENVIRONMENT TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_env):
#     #                 self._build_view_fields(config, [
#     #                     ('environment', 'Environment Type', 'select'),
#     #                     ('in_weld', 'Crack in Weld HAZ', 'switch'),
#     #                     ('cathodic_protection', 'Cathodic Protection', 'select'),
#     #                     ('water_depth_ft', 'Water Depth', 'ft'),
#     #                 ])
                
#     #             # ===========================================================
#     #             # ANALYSIS TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_analysis):
#     #                 with ui.column().classes('w-full gap-0'):
#     #                     self._build_section_header('Control')
#     #                     self._build_view_fields(config, [
#     #                         ('max_years', 'Maximum Years', 'years'),
#     #                         ('n_increments', 'Increments per Bin', ''),
#     #                         ('n_blocks', 'Blocks per Year', ''),
#     #                         ('bs7910_version', 'BS7910 Version', 'select'),
#     #                     ])
                        
#     #                     self._build_section_header('Reference Loads')
#     #                     self._build_view_fields(config, [
#     #                         ('ref_membrane_ratio_pp', 'Pm/σy (Pipe-Pipe)', ''),
#     #                         ('ref_membrane_ratio_pf', 'Pm/σy (Pipe-Flange)', ''),
#     #                         ('ref_bending_ratio', 'Pb/σy', ''),
#     #                     ])
                        
#     #                     self._build_section_header('Weld Geometry')
#     #                     self._build_view_fields(config, [
#     #                         ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
#     #                         ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
#     #                         ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
#     #                     ])
            
#     #         with ui.row().classes('w-full justify-end mt-4'):
#     #             ui.button('Close', on_click=dialog.close).props('flat')
        
#     #     dialog.open()
#     def _show_view_dialog(self, preset: Dict[str, Any]):
#         """Show read-only view of preset values."""
#         config = self._get_full_config(preset)
        
#         with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]'):
#             # Header
#             with ui.row().classes('w-full items-center justify-between mb-4'):
#                 with ui.row().classes('items-center gap-2'):
#                     ui.label(preset['name']).classes('text-xl font-bold')
#                     if preset.get('is_default'):
#                         ui.badge('Default', color='blue').props('outline')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             if preset.get('description'):
#                 ui.label(preset['description']).classes('text-sm text-gray-500 mb-2')
            
#             ui.separator()
            
#             # Tabs - UPDATED to match FIELD_CATEGORIES
#             with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
#                 tab_geo = ui.tab('Geometry', icon='straighten')
#                 tab_mat = ui.tab('Material', icon='science')
#                 tab_scf = ui.tab('SCF', icon='show_chart')
#                 tab_weld = ui.tab('Weld & Loading', icon='construction')  # NEW
#                 tab_env = ui.tab('Environment', icon='water_drop')
#                 tab_analysis = ui.tab('Analysis', icon='tune')
            
#             with ui.tab_panels(tabs, value=tab_geo).classes('w-full').style('min-height: 350px'):
#                 # ===========================================================
#                 # GEOMETRY TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_geo):
#                     self._build_view_fields(config, [
#                         ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
#                         ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
#                     ])
                
#                 # ===========================================================
#                 # MATERIAL TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_mat):
#                     with ui.column().classes('w-full gap-0'):
#                         self._build_section_header('Pipe-Pipe (Weld B)')
#                         self._build_view_fields(config, [
#                             ('pp_yield_mpa', 'Yield Strength (σy)', 'MPa'),
#                             ('pp_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
#                             ('pp_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
#                             ('pp_poisson_ratio', "Poisson's Ratio (ν)", ''),
#                             ('pp_ctod_mm', 'CTOD (δmat)', 'mm'),
#                         ])
                        
#                         self._build_section_header('Pipe-Flange (Weld A/C)')
#                         self._build_view_fields(config, [
#                             ('pf_yield_mpa', 'Yield Strength (σy)', 'MPa'),
#                             ('pf_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
#                             ('pf_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
#                             ('pf_poisson_ratio', "Poisson's Ratio (ν)", ''),
#                             ('pf_ctod_mm', 'CTOD (δmat)', 'mm'),
#                         ])
                
#                 # ===========================================================
#                 # SCF TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_scf):
#                     with ui.column().classes('w-full gap-0'):
#                         self._build_section_header('Pipe-Pipe (Weld B)')
#                         self._build_view_fields(config, [
#                             ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
#                             ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
#                             ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
#                         ])
                        
#                         self._build_section_header('Pipe-Flange (Weld A/C)')
#                         self._build_view_fields(config, [
#                             ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
#                             ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
#                             ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
#                         ])
                
#                 # ===========================================================
#                 # WELD & LOADING TAB (NEW)
#                 # ===========================================================
#                 with ui.tab_panel(tab_weld):
#                     with ui.column().classes('w-full gap-0'):
#                         self._build_section_header('Weld Geometry')
#                         self._build_view_fields(config, [
#                             ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
#                             ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
#                             ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
#                         ])
                        
#                         self._build_section_header('Reference Loads')
#                         self._build_view_fields(config, [
#                             ('ref_membrane_ratio_pp', 'Pm/σy (Pipe-Pipe)', ''),
#                             ('ref_membrane_ratio_pf', 'Pm/σy (Pipe-Flange)', ''),
#                             ('ref_bending_ratio', 'Pb/σy', ''),
#                         ])
                        
#                         self._build_section_header('FAD Constants')
#                         self._build_view_fields(config, [
#                             ('primary_membrane_mpa', 'Primary Membrane (Pm₀)', 'MPa'),
#                             ('primary_bending_mpa', 'Primary Bending (Pb₀)', 'MPa'),
#                             ('km_misalignment', 'Misalignment Factor (km)', ''),
#                         ])
                
#                 # ===========================================================
#                 # ENVIRONMENT TAB (UPDATED - removed water_depth)
#                 # ===========================================================
#                 with ui.tab_panel(tab_env):
#                     self._build_view_fields(config, [
#                         ('environment', 'Environment Type', 'select'),
#                         ('in_weld', 'Crack in Weld HAZ', 'switch'),
#                         ('cathodic_protection', 'Cathodic Protection', 'select'),
#                         # REMOVED: water_depth_ft - batch setting, not preset
#                     ])
                
#                 # ===========================================================
#                 # ANALYSIS TAB (UPDATED - added Paris Law)
#                 # ===========================================================
#                 with ui.tab_panel(tab_analysis):
#                     with ui.column().classes('w-full gap-0'):
#                         self._build_section_header('Analysis Control')
#                         self._build_view_fields(config, [
#                             ('max_years', 'Maximum Years', 'years'),
#                             ('n_increments', 'Increments per Bin', ''),
#                             ('n_blocks', 'Blocks per Year', ''),
#                             ('bs7910_version', 'BS7910 Version', 'select'),
#                         ])
                        
#                         self._build_section_header('Paris Law (blank = auto from environment)')
#                         self._build_view_fields(config, [
#                             ('paris_C1', 'C₁ Coefficient', ''),
#                             ('paris_m1', 'm₁ Exponent', ''),
#                             ('paris_C2', 'C₂ Coefficient', ''),
#                             ('paris_m2', 'm₂ Exponent', ''),
#                             ('paris_delta_K_th', 'ΔK Threshold', 'MPa√m'),
#                             ('paris_delta_K_trans', 'ΔK Transition', 'MPa√m'),
#                         ])
            
#             with ui.row().classes('w-full justify-end mt-4'):
#                 ui.button('Close', on_click=dialog.close).props('flat')
        
#         dialog.open()
    
#     def _build_section_header(self, title: str):
#         """Build a section header within a tab."""
#         with ui.row().classes('w-full items-center gap-2 mt-4 mb-2'):
#             ui.label(title).classes('text-sm font-bold text-primary')
#             ui.element('div').classes('flex-grow h-px bg-gray-200')


#     def _build_view_fields(self, config: Dict[str, Any], fields: list):
#         """Build view-only field rows."""
#         with ui.column().classes('w-full'):
#             for field_id, label, suffix in fields:
#                 meta = FIELD_META.get(field_id, {})
#                 value = config.get(field_id, meta.get('default'))
                
#                 # Format display value
#                 if meta.get('type') == 'select':
#                     display = meta.get('options', {}).get(value, str(value))
#                 elif meta.get('type') == 'switch':
#                     display = 'Yes' if value else 'No'
#                 elif 'fmt' in meta:
#                     try:
#                         display = meta['fmt'] % value
#                     except:
#                         display = str(value)
#                 else:
#                     display = str(value)
                
#                 # Build row
#                 with ui.row().classes('w-full justify-between items-center py-2 px-3 hover:bg-gray-50 rounded'):
#                     ui.label(label).classes('text-sm text-gray-700')
#                     with ui.row().classes('items-center gap-1'):
#                         ui.label(display).classes('font-medium font-mono')
#                         if suffix and suffix not in ('select', 'switch'):
#                             ui.label(suffix).classes('text-xs text-gray-400')
#     # =======================================================================
#     # CREATE / EDIT DIALOG
#     # =======================================================================
    
#     def _show_create_dialog(self):
#         """Show dialog to create new preset."""
#         self._show_editor_dialog(None)
    
#     def _show_edit_dialog(self, preset: Dict[str, Any]):
#         """Show dialog to edit existing preset."""
#         self._show_editor_dialog(preset)
    
#     # def _show_editor_dialog(self, preset: Optional[Dict[str, Any]]):
#     #     """Unified create/edit dialog with tabs."""
#     #     is_edit = preset is not None
#     #     config = self._get_full_config(preset) if preset else dict(PRESET_DEFAULTS)
        
#     #     field_inputs = {}
        
#     #     with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]').style('max-height: 90vh'):
#     #         # Header
#     #         title = f"Edit: {preset['name']}" if is_edit else 'Create New Preset'
#     #         with ui.row().classes('w-full items-center justify-between mb-4'):
#     #             ui.label(title).classes('text-xl font-bold')
#     #             ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#     #         # Name & description
#     #         with ui.row().classes('w-full gap-4 mb-4'):
#     #             name_input = ui.input(
#     #                 label='Preset Name',
#     #                 value=preset['name'] if preset else ''
#     #             ).classes('flex-grow').props('outlined dense')
                
#     #             desc_input = ui.input(
#     #                 label='Description (optional)',
#     #                 value=preset.get('description', '') if preset else ''
#     #             ).classes('flex-grow').props('outlined dense')
            
#     #         ui.separator()
            
#     #         # Tabs with arrows
#     #         with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
#     #             tab_geo = ui.tab('Geometry', icon='straighten')
#     #             tab_mat = ui.tab('Material', icon='science')
#     #             tab_scf = ui.tab('SCF', icon='show_chart')
#     #             tab_env = ui.tab('Environment', icon='water_drop')
#     #             tab_analysis = ui.tab('Analysis', icon='tune')
            
#     #         with ui.tab_panels(tabs, value=tab_geo).classes('w-full'):
#     #             # ===========================================================
#     #             # GEOMETRY TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_geo):
#     #                 with ui.scroll_area().classes('w-full').style('height: 300px'):
#     #                     with ui.column().classes('w-full p-2'):
#     #                         field_inputs['outer_diameter_mm'] = self._build_edit_field(
#     #                             'Outer Diameter (OD)', 'mm', config.get('outer_diameter_mm', 323.85), '%.2f'
#     #                         )
#     #                         field_inputs['wall_thickness_mm'] = self._build_edit_field(
#     #                             'Wall Thickness (WT)', 'mm', config.get('wall_thickness_mm', 31.75), '%.2f'
#     #                         )
                
#     #             # ===========================================================
#     #             # MATERIAL TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_mat):
#     #                 with ui.scroll_area().classes('w-full').style('height: 300px'):
#     #                     with ui.column().classes('w-full p-2'):
#     #                         # Pipe-Pipe section
#     #                         self._build_section_header('Pipe-Pipe (Weld B)')
#     #                         field_inputs['pp_yield_mpa'] = self._build_edit_field(
#     #                             'Yield Strength (σy)', 'MPa', config.get('pp_yield_mpa', 555), '%.0f'
#     #                         )
#     #                         field_inputs['pp_ultimate_mpa'] = self._build_edit_field(
#     #                             'Ultimate Strength (σu)', 'MPa', config.get('pp_ultimate_mpa', 625), '%.0f'
#     #                         )
#     #                         field_inputs['pp_elastic_modulus_mpa'] = self._build_edit_field(
#     #                             'Elastic Modulus (E)', 'MPa', config.get('pp_elastic_modulus_mpa', 207000), '%.0f'
#     #                         )
#     #                         field_inputs['pp_poisson_ratio'] = self._build_edit_field(
#     #                             "Poisson's Ratio (ν)", '', config.get('pp_poisson_ratio', 0.3), '%.2f'
#     #                         )
#     #                         field_inputs['pp_ctod_mm'] = self._build_edit_field(
#     #                             'CTOD (δmat)', 'mm', config.get('pp_ctod_mm', 0.254), '%.3f'
#     #                         )
                            
#     #                         # Pipe-Flange section
#     #                         self._build_section_header('Pipe-Flange (Weld A/C)')
#     #                         field_inputs['pf_yield_mpa'] = self._build_edit_field(
#     #                             'Yield Strength (σy)', 'MPa', config.get('pf_yield_mpa', 529), '%.0f'
#     #                         )
#     #                         field_inputs['pf_ultimate_mpa'] = self._build_edit_field(
#     #                             'Ultimate Strength (σu)', 'MPa', config.get('pf_ultimate_mpa', 691), '%.0f'
#     #                         )
#     #                         field_inputs['pf_elastic_modulus_mpa'] = self._build_edit_field(
#     #                             'Elastic Modulus (E)', 'MPa', config.get('pf_elastic_modulus_mpa', 207000), '%.0f'
#     #                         )
#     #                         field_inputs['pf_poisson_ratio'] = self._build_edit_field(
#     #                             "Poisson's Ratio (ν)", '', config.get('pf_poisson_ratio', 0.3), '%.2f'
#     #                         )
#     #                         field_inputs['pf_ctod_mm'] = self._build_edit_field(
#     #                             'CTOD (δmat)', 'mm', config.get('pf_ctod_mm', 0.254), '%.3f'
#     #                         )
                
#     #             # ===========================================================
#     #             # SCF TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_scf):
#     #                 with ui.scroll_area().classes('w-full').style('height: 300px'):
#     #                     with ui.column().classes('w-full p-2'):
#     #                         # Pipe-Pipe
#     #                         self._build_section_header('Pipe-Pipe (Weld B)')
#     #                         field_inputs['scf_pp_ktm'] = self._build_edit_field(
#     #                             'Membrane SCF (ktm)', '', config.get('scf_pp_ktm', 1.1), '%.2f'
#     #                         )
#     #                         field_inputs['scf_pp_ktb'] = self._build_edit_field(
#     #                             'Bending SCF (ktb)', '', config.get('scf_pp_ktb', 1.0), '%.2f'
#     #                         )
#     #                         field_inputs['scf_pp_ksr'] = self._build_edit_field(
#     #                             'Reference SCF (ksr)', '', config.get('scf_pp_ksr', 1.1), '%.2f'
#     #                         )
                            
#     #                         # Pipe-Flange
#     #                         self._build_section_header('Pipe-Flange (Weld A/C)')
#     #                         field_inputs['scf_pf_ktm'] = self._build_edit_field(
#     #                             'Membrane SCF (ktm)', '', config.get('scf_pf_ktm', 1.1), '%.2f'
#     #                         )
#     #                         field_inputs['scf_pf_ktb'] = self._build_edit_field(
#     #                             'Bending SCF (ktb)', '', config.get('scf_pf_ktb', 1.0), '%.2f'
#     #                         )
#     #                         field_inputs['scf_pf_ksr'] = self._build_edit_field(
#     #                             'Reference SCF (ksr)', '', config.get('scf_pf_ksr', 1.1), '%.2f'
#     #                         )
                
#     #             # ===========================================================
#     #             # ENVIRONMENT TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_env):
#     #                 with ui.scroll_area().classes('w-full').style('height: 300px'):
#     #                     with ui.column().classes('w-full p-2'):
#     #                         field_inputs['environment'] = self._build_edit_select(
#     #                             'Environment Type',
#     #                             {'AIR': 'Air', 'MARINE': 'Marine'},
#     #                             config.get('environment', 'MARINE')
#     #                         )
#     #                         field_inputs['in_weld'] = self._build_edit_switch(
#     #                             'Crack in Weld HAZ',
#     #                             config.get('in_weld', True)
#     #                         )
#     #                         field_inputs['cathodic_protection'] = self._build_edit_select(
#     #                             'Cathodic Protection',
#     #                             {'FREE': 'Free Corrosion', '-850': '-850 mV', '-1100': '-1100 mV'},
#     #                             config.get('cathodic_protection', '-850')
#     #                         )
#     #                         field_inputs['water_depth_ft'] = self._build_edit_field(
#     #                             'Water Depth', 'ft', config.get('water_depth_ft', 5000), '%.0f'
#     #                         )
                
#     #             # ===========================================================
#     #             # ANALYSIS TAB
#     #             # ===========================================================
#     #             with ui.tab_panel(tab_analysis):
#     #                 with ui.scroll_area().classes('w-full').style('height: 300px'):
#     #                     with ui.column().classes('w-full p-2'):
#     #                         # Control
#     #                         self._build_section_header('Control')
#     #                         field_inputs['max_years'] = self._build_edit_field(
#     #                             'Maximum Years', 'years', config.get('max_years', 60), '%.0f'
#     #                         )
#     #                         field_inputs['n_increments'] = self._build_edit_field(
#     #                             'Increments per Bin', '', config.get('n_increments', 100), '%.0f'
#     #                         )
#     #                         field_inputs['n_blocks'] = self._build_edit_field(
#     #                             'Blocks per Year', '', config.get('n_blocks', 1), '%.0f'
#     #                         )
#     #                         field_inputs['bs7910_version'] = self._build_edit_select(
#     #                             'BS7910 Version',
#     #                             {2005: '2005', 2015: '2015'},
#     #                             config.get('bs7910_version', 2015)
#     #                         )
                            
#     #                         # Reference Loads
#     #                         self._build_section_header('Reference Loads')
#     #                         field_inputs['ref_membrane_ratio_pp'] = self._build_edit_field(
#     #                             'Pm/σy Ratio (Pipe-Pipe)', '', config.get('ref_membrane_ratio_pp', 0.80), '%.2f'
#     #                         )
#     #                         field_inputs['ref_membrane_ratio_pf'] = self._build_edit_field(
#     #                             'Pm/σy Ratio (Pipe-Flange)', '', config.get('ref_membrane_ratio_pf', 0.67), '%.2f'
#     #                         )
#     #                         field_inputs['ref_bending_ratio'] = self._build_edit_field(
#     #                             'Pb/σy Ratio', '', config.get('ref_bending_ratio', 0.0), '%.2f'
#     #                         )
                            
#     #                         # Weld Geometry
#     #                         self._build_section_header('Weld Geometry')
#     #                         field_inputs['weld_attachment_length_mm'] = self._build_edit_field(
#     #                             'Attachment Length', 'mm', config.get('weld_attachment_length_mm', 10.0), '%.1f'
#     #                         )
#     #                         field_inputs['weld_hi_low_mm'] = self._build_edit_field(
#     #                             'Hi-Lo Misalignment', 'mm', config.get('weld_hi_low_mm', 1.0), '%.1f'
#     #                         )
#     #                         field_inputs['weld_wt_tolerance_percent'] = self._build_edit_field(
#     #                             'WT Tolerance', '%', config.get('weld_wt_tolerance_percent', 0.0), '%.1f'
#     #                         )
            
#     #         ui.separator()
            
#     #         # Footer
#     #         with ui.row().classes('w-full justify-between mt-4'):
#     #             ui.button('Cancel', on_click=dialog.close).props('flat')
                
#     #             async def save():
#     #                 name = name_input.value.strip()
#     #                 if not name:
#     #                     ui.notify('Name is required', type='warning')
#     #                     return
                    
#     #                 # Collect all field values
#     #                 new_config = {}
#     #                 for fid, inp in field_inputs.items():
#     #                     new_config[fid] = inp.value
                    
#     #                 if is_edit:
#     #                     await self.handlers.on_update_preset(
#     #                         preset['id'], name, desc_input.value, new_config
#     #                     )
#     #                 else:
#     #                     await self.handlers.on_create_preset(
#     #                         name, desc_input.value, new_config
#     #                     )
                    
#     #                 dialog.close()
#     #                 self.refresh()
                
#     #             ui.button(
#     #                 'Update' if is_edit else 'Create',
#     #                 icon='save',
#     #                 on_click=save
#     #             ).props('unelevated color=primary')
        
#     #     dialog.open()

#     def _show_editor_dialog(self, preset: Optional[Dict[str, Any]]):
#         """Unified create/edit dialog with tabs."""
#         is_edit = preset is not None
#         config = self._get_full_config(preset) if preset else dict(PRESET_DEFAULTS)
        
#         field_inputs = {}
        
#         with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]').style('max-height: 90vh'):
#             # Header
#             title = f"Edit: {preset['name']}" if is_edit else 'Create New Preset'
#             with ui.row().classes('w-full items-center justify-between mb-4'):
#                 ui.label(title).classes('text-xl font-bold')
#                 ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
#             # Name & description
#             with ui.row().classes('w-full gap-4 mb-4'):
#                 name_input = ui.input(
#                     label='Preset Name',
#                     value=preset['name'] if preset else ''
#                 ).classes('flex-grow').props('outlined dense')
                
#                 desc_input = ui.input(
#                     label='Description (optional)',
#                     value=preset.get('description', '') if preset else ''
#                 ).classes('flex-grow').props('outlined dense')
            
#             ui.separator()
            
#             # Tabs - UPDATED to match FIELD_CATEGORIES
#             with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
#                 tab_geo = ui.tab('Geometry', icon='straighten')
#                 tab_mat = ui.tab('Material', icon='science')
#                 tab_scf = ui.tab('SCF', icon='show_chart')
#                 tab_weld = ui.tab('Weld & Loading', icon='construction')  # NEW
#                 tab_env = ui.tab('Environment', icon='water_drop')
#                 tab_analysis = ui.tab('Analysis', icon='tune')
            
#             with ui.tab_panels(tabs, value=tab_geo).classes('w-full'):
#                 # ===========================================================
#                 # GEOMETRY TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_geo):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             field_inputs['outer_diameter_mm'] = self._build_edit_field(
#                                 'Outer Diameter (OD)', 'mm', config.get('outer_diameter_mm', 546.1), '%.2f'
#                             )
#                             field_inputs['wall_thickness_mm'] = self._build_edit_field(
#                                 'Wall Thickness (WT)', 'mm', config.get('wall_thickness_mm', 25.4), '%.2f'
#                             )
                
#                 # ===========================================================
#                 # MATERIAL TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_mat):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             # Pipe-Pipe section
#                             self._build_section_header('Pipe-Pipe (Weld B)')
#                             field_inputs['pp_yield_mpa'] = self._build_edit_field(
#                                 'Yield Strength (σy)', 'MPa', config.get('pp_yield_mpa', 555), '%.0f'
#                             )
#                             field_inputs['pp_ultimate_mpa'] = self._build_edit_field(
#                                 'Ultimate Strength (σu)', 'MPa', config.get('pp_ultimate_mpa', 625), '%.0f'
#                             )
#                             field_inputs['pp_elastic_modulus_mpa'] = self._build_edit_field(
#                                 'Elastic Modulus (E)', 'MPa', config.get('pp_elastic_modulus_mpa', 207000), '%.0f'
#                             )
#                             field_inputs['pp_poisson_ratio'] = self._build_edit_field(
#                                 "Poisson's Ratio (ν)", '', config.get('pp_poisson_ratio', 0.3), '%.2f'
#                             )
#                             field_inputs['pp_ctod_mm'] = self._build_edit_field(
#                                 'CTOD (δmat)', 'mm', config.get('pp_ctod_mm', 0.254), '%.3f'
#                             )
                            
#                             # Pipe-Flange section
#                             self._build_section_header('Pipe-Flange (Weld A/C)')
#                             field_inputs['pf_yield_mpa'] = self._build_edit_field(
#                                 'Yield Strength (σy)', 'MPa', config.get('pf_yield_mpa', 529), '%.0f'
#                             )
#                             field_inputs['pf_ultimate_mpa'] = self._build_edit_field(
#                                 'Ultimate Strength (σu)', 'MPa', config.get('pf_ultimate_mpa', 691), '%.0f'
#                             )
#                             field_inputs['pf_elastic_modulus_mpa'] = self._build_edit_field(
#                                 'Elastic Modulus (E)', 'MPa', config.get('pf_elastic_modulus_mpa', 207000), '%.0f'
#                             )
#                             field_inputs['pf_poisson_ratio'] = self._build_edit_field(
#                                 "Poisson's Ratio (ν)", '', config.get('pf_poisson_ratio', 0.3), '%.2f'
#                             )
#                             field_inputs['pf_ctod_mm'] = self._build_edit_field(
#                                 'CTOD (δmat)', 'mm', config.get('pf_ctod_mm', 0.254), '%.3f'
#                             )
                
#                 # ===========================================================
#                 # SCF TAB
#                 # ===========================================================
#                 with ui.tab_panel(tab_scf):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             # Pipe-Pipe
#                             self._build_section_header('Pipe-Pipe (Weld B)')
#                             field_inputs['scf_pp_ktm'] = self._build_edit_field(
#                                 'Membrane SCF (ktm)', '', config.get('scf_pp_ktm', 1.1), '%.2f'
#                             )
#                             field_inputs['scf_pp_ktb'] = self._build_edit_field(
#                                 'Bending SCF (ktb)', '', config.get('scf_pp_ktb', 1.0), '%.2f'
#                             )
#                             field_inputs['scf_pp_ksr'] = self._build_edit_field(
#                                 'Reference SCF (ksr)', '', config.get('scf_pp_ksr', 1.1), '%.2f'
#                             )
                            
#                             # Pipe-Flange
#                             self._build_section_header('Pipe-Flange (Weld A/C)')
#                             field_inputs['scf_pf_ktm'] = self._build_edit_field(
#                                 'Membrane SCF (ktm)', '', config.get('scf_pf_ktm', 1.1), '%.2f'
#                             )
#                             field_inputs['scf_pf_ktb'] = self._build_edit_field(
#                                 'Bending SCF (ktb)', '', config.get('scf_pf_ktb', 1.0), '%.2f'
#                             )
#                             field_inputs['scf_pf_ksr'] = self._build_edit_field(
#                                 'Reference SCF (ksr)', '', config.get('scf_pf_ksr', 1.1), '%.2f'
#                             )
                
#                 # ===========================================================
#                 # WELD & LOADING TAB (NEW)
#                 # ===========================================================
#                 with ui.tab_panel(tab_weld):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             # Weld Geometry
#                             self._build_section_header('Weld Geometry')
#                             field_inputs['weld_attachment_length_mm'] = self._build_edit_field(
#                                 'Attachment Length', 'mm', config.get('weld_attachment_length_mm', 10.0), '%.1f'
#                             )
#                             field_inputs['weld_hi_low_mm'] = self._build_edit_field(
#                                 'Hi-Lo Misalignment', 'mm', config.get('weld_hi_low_mm', 1.0), '%.1f'
#                             )
#                             field_inputs['weld_wt_tolerance_percent'] = self._build_edit_field(
#                                 'WT Tolerance', '%', config.get('weld_wt_tolerance_percent', 0.0), '%.1f'
#                             )
                            
#                             # Reference Loads
#                             self._build_section_header('Reference Loads')
#                             field_inputs['ref_membrane_ratio_pp'] = self._build_edit_field(
#                                 'Pm/σy Ratio (Pipe-Pipe)', '', config.get('ref_membrane_ratio_pp', 0.80), '%.2f'
#                             )
#                             field_inputs['ref_membrane_ratio_pf'] = self._build_edit_field(
#                                 'Pm/σy Ratio (Pipe-Flange)', '', config.get('ref_membrane_ratio_pf', 0.67), '%.2f'
#                             )
#                             field_inputs['ref_bending_ratio'] = self._build_edit_field(
#                                 'Pb/σy Ratio', '', config.get('ref_bending_ratio', 0.0), '%.2f'
#                             )
                            
#                             # FAD Constants
#                             self._build_section_header('FAD Constants (blank = use defaults)')
#                             field_inputs['primary_membrane_mpa'] = self._build_edit_field(
#                                 'Primary Membrane (Pm₀)', 'MPa', config.get('primary_membrane_mpa'), '%.1f'
#                             )
#                             field_inputs['primary_bending_mpa'] = self._build_edit_field(
#                                 'Primary Bending (Pb₀)', 'MPa', config.get('primary_bending_mpa'), '%.1f'
#                             )
#                             field_inputs['km_misalignment'] = self._build_edit_field(
#                                 'Misalignment Factor (km)', '', config.get('km_misalignment'), '%.3f'
#                             )
                
#                 # ===========================================================
#                 # ENVIRONMENT TAB (UPDATED - removed water_depth)
#                 # ===========================================================
#                 with ui.tab_panel(tab_env):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             field_inputs['environment'] = self._build_edit_select(
#                                 'Environment Type',
#                                 {'AIR': 'Air', 'MARINE': 'Marine'},
#                                 config.get('environment', 'MARINE')
#                             )
#                             field_inputs['in_weld'] = self._build_edit_switch(
#                                 'Crack in Weld HAZ',
#                                 config.get('in_weld', True)
#                             )
#                             field_inputs['cathodic_protection'] = self._build_edit_select(
#                                 'Cathodic Protection',
#                                 {'FREE': 'Free Corrosion', '-850': '-850 mV', '-1100': '-1100 mV'},
#                                 config.get('cathodic_protection', '-850')
#                             )
#                             # REMOVED: water_depth_ft - batch setting, not preset
                
#                 # ===========================================================
#                 # ANALYSIS TAB (UPDATED - added Paris Law)
#                 # ===========================================================
#                 with ui.tab_panel(tab_analysis):
#                     with ui.scroll_area().classes('w-full').style('height: 300px'):
#                         with ui.column().classes('w-full p-2'):
#                             # Control
#                             self._build_section_header('Analysis Control')
#                             field_inputs['max_years'] = self._build_edit_field(
#                                 'Maximum Years', 'years', config.get('max_years', 60), '%.0f'
#                             )
#                             field_inputs['n_increments'] = self._build_edit_field(
#                                 'Increments per Bin', '', config.get('n_increments', 1), '%.0f'
#                             )
#                             field_inputs['n_blocks'] = self._build_edit_field(
#                                 'Blocks per Year', '', config.get('n_blocks', 1), '%.0f'
#                             )
#                             field_inputs['bs7910_version'] = self._build_edit_select(
#                                 'BS7910 Version',
#                                 {2005: '2005', 2015: '2015'},
#                                 config.get('bs7910_version', 2015)
#                             )
                            
#                             # Paris Law
#                             self._build_section_header('Paris Law (blank = auto from environment)')
#                             field_inputs['paris_C1'] = self._build_edit_field(
#                                 'C₁ Coefficient', '', config.get('paris_C1'), '%.2e'
#                             )
#                             field_inputs['paris_m1'] = self._build_edit_field(
#                                 'm₁ Exponent', '', config.get('paris_m1'), '%.2f'
#                             )
#                             field_inputs['paris_C2'] = self._build_edit_field(
#                                 'C₂ Coefficient', '', config.get('paris_C2'), '%.2e'
#                             )
#                             field_inputs['paris_m2'] = self._build_edit_field(
#                                 'm₂ Exponent', '', config.get('paris_m2'), '%.2f'
#                             )
#                             field_inputs['paris_delta_K_th'] = self._build_edit_field(
#                                 'ΔK Threshold', 'MPa√m', config.get('paris_delta_K_th'), '%.2f'
#                             )
#                             field_inputs['paris_delta_K_trans'] = self._build_edit_field(
#                                 'ΔK Transition', 'MPa√m', config.get('paris_delta_K_trans'), '%.2f'
#                             )
            
#             ui.separator()
            
#             # Footer
#             with ui.row().classes('w-full justify-between mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def save():
#                     name = name_input.value.strip()
#                     if not name:
#                         ui.notify('Name is required', type='warning')
#                         return
                    
#                     # Collect all field values
#                     new_config = {}
#                     for fid, inp in field_inputs.items():
#                         new_config[fid] = inp.value
                    
#                     if is_edit:
#                         await self.handlers.on_update_preset(
#                             preset['id'], name, desc_input.value, new_config
#                         )
#                     else:
#                         await self.handlers.on_create_preset(
#                             name, desc_input.value, new_config
#                         )
                    
#                     dialog.close()
#                     self.refresh()
                
#                 ui.button(
#                     'Update' if is_edit else 'Create',
#                     icon='save',
#                     on_click=save
#                 ).props('unelevated color=primary')
        
#         dialog.open()

#     def _build_edit_field(self, label: str, suffix: str, value: Any, fmt: str = '%.2f'):
#         """Build an edit field row with label on left, input on right."""
#         with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
#             ui.label(label).classes('text-sm text-gray-700')
#             with ui.row().classes('items-center'):
#                 inp = ui.number(
#                     value=value,
#                     format=fmt
#                 ).classes('w-32').props('outlined dense')
#                 # Always reserve space for suffix to keep alignment
#                 ui.label(suffix if suffix else '').classes('text-xs text-gray-400 w-12 text-right')
#         return inp


#     def _build_edit_select(self, label: str, options: dict, value: Any):
#         """Build a select field row with label on left, select on right."""
#         with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
#             ui.label(label).classes('text-sm text-gray-700')
#             with ui.row().classes('items-center'):
#                 inp = ui.select(
#                     options=options,
#                     value=value
#                 ).classes('w-40').props('outlined dense')
#                 # Reserve space to match other fields
#                 ui.label('').classes('w-12')
#         return inp


#     def _build_edit_switch(self, label: str, value: bool):
#         """Build a boolean field row with label on left, select on right."""
#         with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
#             ui.label(label).classes('text-sm text-gray-700')
#             with ui.row().classes('items-center'):
#                 inp = ui.select(
#                     options={True: 'Yes', False: 'No'},
#                     value=value
#                 ).classes('w-40').props('outlined dense')
#                 ui.label('').classes('w-12')
#         return inp
    
#     def _create_field_input(self, field_id: str, meta: Dict[str, Any], value: Any):
#         """Create appropriate input widget for a field."""
#         label = meta.get('label', field_id)
#         suffix = meta.get('suffix', '')
#         field_type = meta.get('type', 'number')
        
#         if field_type == 'select':
#             return ui.select(
#                 label=label,
#                 options=meta.get('options', {}),
#                 value=value
#             ).classes('w-full').props('dense')
        
#         elif field_type == 'switch':
#             with ui.row().classes('w-full items-center justify-between'):
#                 ui.label(label).classes('text-sm')
#                 sw = ui.switch('', value=value)
#             return sw
        
#         else:  # number
#             return ui.number(
#                 label=f"{label} ({suffix})" if suffix else label,
#                 value=value,
#                 format=meta.get('fmt', '%.2f')
#             ).classes('w-full').props('dense')
    
#     def _get_full_config(self, preset: Dict[str, Any]) -> Dict[str, Any]:
#         """Get preset config merged with defaults."""
#         config = dict(PRESET_DEFAULTS)
#         try:
#             saved = json.loads(preset.get('config_json', '{}'))
#             config.update(saved)
#         except:
#             pass
#         return config
    
#     # =======================================================================
#     # DELETE CONFIRMATION
#     # =======================================================================
    
#     def _confirm_delete(self, preset_id: str, name: str):
#         """Show delete confirmation."""
#         with ui.dialog() as dialog, ui.card().classes('w-72'):
#             ui.label('Delete Preset?').classes('text-lg font-bold')
#             ui.label(f'Delete "{name}"?').classes('text-gray-600')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=dialog.close).props('flat')
                
#                 async def do_delete():
#                     await self.handlers.on_delete_preset(preset_id)
#                     dialog.close()
#                     self._selected_preset_id = None
#                     self.refresh()
                
#                 ui.button('Delete', icon='delete', on_click=do_delete).props(
#                     'unelevated color=negative'
#                 )
        
#         dialog.open()
    
#     def refresh(self):
#         """Refresh panel."""
#         self._rebuild()































# app/screens/fatigue/batch/components/settings_panel.py
"""Settings panel with histogram selector and compact preset manager."""

import json
import logging
from typing import TYPE_CHECKING, Dict, Any, Optional

from nicegui import ui

if TYPE_CHECKING:
    from ..state import FatigueBatchState
    from ..handlers import FatigueBatchHandlers

from app.services.fatigue.types import Environment, CathodicProtection, BS7910Version

logger = logging.getLogger(__name__)


# ===========================================================================
# ALL PRESET FIELDS - Matches single mode exactly
# ===========================================================================

FIELD_CATEGORIES = [
    ('Geometry', [
        ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
        ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
    ]),
    ('Material', [
        ('_header_pp', 'Pipe-Pipe (Weld B)', None),
        ('pp_yield_mpa', 'Yield Strength σy', 'MPa'),
        ('pp_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
        ('pp_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
        ('pp_poisson_ratio', "Poisson's Ratio ν", ''),
        ('pp_ctod_mm', 'CTOD δmat', 'mm'),
        ('_header_pf', 'Pipe-Flange (Weld A/C)', None),
        ('pf_yield_mpa', 'Yield Strength σy', 'MPa'),
        ('pf_ultimate_mpa', 'Ultimate Strength σu', 'MPa'),
        ('pf_elastic_modulus_mpa', 'Elastic Modulus E', 'MPa'),
        ('pf_poisson_ratio', "Poisson's Ratio ν", ''),
        ('pf_ctod_mm', 'CTOD δmat', 'mm'),
    ]),
    ('SCF', [
        ('_header_pp', 'Pipe-Pipe (Weld B)', None),
        ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
        ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
        ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
        ('_header_pf', 'Pipe-Flange (Weld A/C)', None),
        ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
        ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
        ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
    ]),
    ('Weld & Loading', [
        ('_header_weld', 'Weld Geometry', None),
        ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
        ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
        ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
        ('_header_loading', 'Reference Loads', None),
        ('ref_membrane_ratio_pp', 'Pm/σy Ratio (Pipe-Pipe)', ''),
        ('ref_membrane_ratio_pf', 'Pm/σy Ratio (Pipe-Flange)', ''),
        ('ref_bending_ratio', 'Pb/σy Ratio', ''),
        ('_header_fad', 'FAD Constants', None),
        ('primary_membrane_mpa', 'Primary Membrane (Pm₀)', 'MPa'),
        ('primary_bending_mpa', 'Primary Bending (Pb₀)', 'MPa'),
        ('km_misalignment', 'Misalignment Factor (km)', ''),
    ]),
    ('Environment', [
        ('environment', 'Environment Type', 'select'),
        ('in_weld', 'Crack in Weld HAZ', 'switch'),
        ('cathodic_protection', 'Cathodic Protection', 'select'),
        # REMOVED: water_depth_ft - this is a batch setting, not a preset setting
    ]),
    ('Analysis', [
        ('_header_control', 'Analysis Control', None),
        ('max_years', 'Maximum Years', 'years'),
        ('n_increments', 'Increments per Bin', ''),
        ('n_blocks', 'Blocks per Year', ''),
        ('bs7910_version', 'BS7910 Version', 'select'),
        ('_header_paris', 'Paris Law (leave blank for auto)', None),
        ('paris_C1', 'C₁ Coefficient', ''),
        ('paris_m1', 'm₁ Exponent', ''),
        ('paris_C2', 'C₂ Coefficient', ''),
        ('paris_m2', 'm₂ Exponent', ''),
        ('paris_delta_K_th', 'ΔK Threshold', 'MPa√m'),
        ('paris_delta_K_trans', 'ΔK Transition', 'MPa√m'),
    ]),
]

# Field metadata
FIELD_META = {
    'outer_diameter_mm': {'default': 546.1, 'fmt': '%.2f'},
    'wall_thickness_mm': {'default': 25.4, 'fmt': '%.2f'},
    'pp_yield_mpa': {'default': 555, 'fmt': '%.0f'},
    'pp_ultimate_mpa': {'default': 625, 'fmt': '%.0f'},
    'pp_elastic_modulus_mpa': {'default': 207000, 'fmt': '%.0f'},
    'pp_poisson_ratio': {'default': 0.3, 'fmt': '%.2f'},
    'pp_ctod_mm': {'default': 0.254, 'fmt': '%.3f'},
    'pf_yield_mpa': {'default': 529, 'fmt': '%.0f'},
    'pf_ultimate_mpa': {'default': 691, 'fmt': '%.0f'},
    'pf_elastic_modulus_mpa': {'default': 207000, 'fmt': '%.0f'},
    'pf_poisson_ratio': {'default': 0.3, 'fmt': '%.2f'},
    'pf_ctod_mm': {'default': 0.254, 'fmt': '%.3f'},
    'scf_pp_ktm': {'default': 1.1, 'fmt': '%.2f'},
    'scf_pp_ktb': {'default': 1.0, 'fmt': '%.2f'},
    'scf_pp_ksr': {'default': 1.1, 'fmt': '%.2f'},
    'scf_pf_ktm': {'default': 1.1, 'fmt': '%.2f'},
    'scf_pf_ktb': {'default': 1.0, 'fmt': '%.2f'},
    'scf_pf_ksr': {'default': 1.1, 'fmt': '%.2f'},
    'weld_attachment_length_mm': {'default': 10.0, 'fmt': '%.1f'},
    'weld_hi_low_mm': {'default': 1.0, 'fmt': '%.1f'},
    'weld_wt_tolerance_percent': {'default': 0.0, 'fmt': '%.1f'},
    'environment': {'default': 'MARINE', 'type': 'select', 'options': {e.value: e.value for e in Environment}},
    'in_weld': {'default': True, 'type': 'switch'},
    'cathodic_protection': {'default': '-850', 'type': 'select', 'options': {cp.value: cp.value for cp in CathodicProtection}},
    'ref_membrane_ratio_pp': {'default': 0.80, 'fmt': '%.2f'},
    'ref_membrane_ratio_pf': {'default': 0.67, 'fmt': '%.2f'},
    'ref_bending_ratio': {'default': 0.0, 'fmt': '%.2f'},
    'max_years': {'default': 60, 'fmt': '%.0f'},
    'n_increments': {'default': 1, 'fmt': '%.0f'},
    'n_blocks': {'default': 1, 'fmt': '%.0f'},
    'bs7910_version': {'default': 2015, 'type': 'select', 'options': {v.value: str(v.value) for v in BS7910Version}},
    # 'water_depth_ft': {'default': 5000, 'fmt': '%.0f'},
    # FAD Constants
    'primary_membrane_mpa': {'default': None, 'fmt': '%.1f'},
    'primary_bending_mpa': {'default': None, 'fmt': '%.1f'},
    'km_misalignment': {'default': None, 'fmt': '%.3f'},
    
    # Paris Law (None = derive from environment)
    'paris_C1': {'default': None, 'fmt': '%.2e'},
    'paris_m1': {'default': None, 'fmt': '%.2f'},
    'paris_C2': {'default': None, 'fmt': '%.2e'},
    'paris_m2': {'default': None, 'fmt': '%.2f'},
    'paris_delta_K_th': {'default': None, 'fmt': '%.2f'},
    'paris_delta_K_trans': {'default': None, 'fmt': '%.2f'},
}

PRESET_DEFAULTS = {k: v['default'] for k, v in FIELD_META.items()}

class SettingsPanel:
    """
    Settings panel with histogram selector and compact preset manager.
    
    Layout:
    - Histogram section (always visible, critical)
    - Preset Manager: dropdown + action buttons
    """
    
    def __init__(self, state: 'FatigueBatchState', handlers: 'FatigueBatchHandlers'):
        self.state = state
        self.handlers = handlers
        self._inputs = {}
        self._container = None
        self._preset_select = None
        self._build()
    
    def _build(self):
        self._container = ui.column().classes('w-full')
        self._rebuild()
    
    def _rebuild(self):
        self._container.clear()
        self._inputs.clear()
        
        with self._container:
            # ===============================================================
            # HISTOGRAM SECTION (Critical - always visible)
            # ===============================================================
            with ui.card().classes('w-full').props('flat bordered'):
                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Histogram').classes('font-bold text-sm')
                    
                    if self.state.histogram_path:
                        ui.icon('check_circle', color='positive', size='xs')
                    else:
                        ui.icon('warning', color='warning', size='xs')
                
                with ui.row().classes('w-full gap-1 mt-2'):
                    self._inputs['histogram_path'] = ui.input(
                        placeholder='Select histogram folder...',
                        value=self.state.histogram_path or ''
                    ).classes('flex-grow').props('dense')
                    self._inputs['histogram_path'].on(
                        'update:model-value',
                        lambda e: self._on_histogram_change(e.args)
                    )
                    
                    ui.button(icon='folder_open', on_click=self._browse_histogram).props('flat dense')
                
                with ui.row().classes('w-full items-center gap-2 mt-2'):
                    ui.label('Water Depth:').classes('text-xs text-gray-500')
                    self._inputs['water_depth'] = ui.number(
                        value=self.state.shared_defaults.get('water_depth_ft', 5000),
                        suffix='ft',
                        min=0,
                        step=100
                    ).classes('w-24').props('dense')
                    self._inputs['water_depth'].on(
                        'update:model-value',
                        lambda e: self.handlers.on_shared_setting_change('water_depth_ft', e.args)
                    )
            
            # ===============================================================
            # PRESET MANAGER (Compact)
            # ===============================================================
            with ui.card().classes('w-full mt-2').props('flat bordered'):
                ui.label('Presets').classes('font-bold text-sm mb-2')
                
                presets = self.handlers.get_presets()
                preset_options = {p['id']: p['name'] for p in presets}
                
                # Dropdown on its own row
                self._preset_select = ui.select(
                    options=preset_options,
                    label='Select Preset',
                    value=None
                ).classes('w-full').props('dense clearable')
                
                # Action buttons row
                with ui.row().classes('w-full justify-start gap-1 mt-2'):
                    ui.button(icon='visibility', on_click=self._view_selected).props(
                        'flat dense round'
                    ).tooltip('View Details')
                    
                    ui.button(icon='edit', on_click=self._edit_selected).props(
                        'flat dense round'
                    ).tooltip('Edit Preset')
                    
                    ui.button(icon='delete', on_click=self._delete_selected).props(
                        'flat dense round color=negative'
                    ).tooltip('Delete Preset')
                
                # Create new button
                ui.button('Create New Preset', icon='add',
                        on_click=self._show_create_dialog
                ).props('flat dense color=primary').classes('w-full mt-2')
    
    
    
    def _get_selected_preset(self) -> Optional[Dict[str, Any]]:
        """Get the currently selected preset data."""
        # Read directly from the select widget instead of stored variable
        preset_id = self._preset_select.value if self._preset_select else None
        
        if not preset_id:
            return None
        
        presets = self.handlers.get_presets()
        for p in presets:
            if p['id'] == preset_id:
                return p
        return None
    
    def _view_selected(self):
        """View the selected preset."""
        preset = self._get_selected_preset()
        if not preset:
            ui.notify('Select a preset first', type='info')
            return
        self._show_view_dialog(preset)
    
    def _edit_selected(self):
        """Edit the selected preset."""
        preset = self._get_selected_preset()
        if not preset:
            ui.notify('Select a preset first', type='info')
            return
        if preset.get('is_default'):
            ui.notify('Cannot edit default presets', type='warning')
            return
        self._show_edit_dialog(preset)
    
    def _delete_selected(self):
        """Delete the selected preset."""
        preset = self._get_selected_preset()
        if not preset:
            ui.notify('Select a preset first', type='info')
            return
        if preset.get('is_default'):
            ui.notify('Cannot delete default presets', type='warning')
            return
        self._confirm_delete(preset['id'], preset['name'])
    
    def _browse_histogram(self):
        """Open folder browser for histogram path."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            initial_dir = self.state.histogram_path or '.'
            folder = filedialog.askdirectory(
                title='Select Histogram Dataset Folder',
                initialdir=initial_dir
            )
            
            root.destroy()
            
            if folder:
                self._inputs['histogram_path'].value = folder
                self._on_histogram_change(folder)
                
        except Exception as e:
            ui.notify(f"Browse failed: {e}", type='warning')
    
    def _on_histogram_change(self, path):
        """Handle histogram path change."""
        if isinstance(path, (list, tuple)):
            path = path[0] if path else ''
        self.handlers.on_histogram_path_change(path)
    
    # =======================================================================
    # VIEW DIALOG
    # =======================================================================
    
    def _show_view_dialog(self, preset: Dict[str, Any]):
        """Show read-only view of preset values."""
        config = self._get_full_config(preset)
        
        with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]'):
            # Header
            with ui.row().classes('w-full items-center justify-between mb-4'):
                with ui.row().classes('items-center gap-2'):
                    ui.label(preset['name']).classes('text-xl font-bold')
                    if preset.get('is_default'):
                        ui.badge('Default', color='blue').props('outline')
                ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
            if preset.get('description'):
                ui.label(preset['description']).classes('text-sm text-gray-500 mb-2')
            
            ui.separator()
            
            # Tabs - UPDATED to match FIELD_CATEGORIES
            with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
                tab_geo = ui.tab('Geometry', icon='straighten')
                tab_mat = ui.tab('Material', icon='science')
                tab_scf = ui.tab('SCF', icon='show_chart')
                tab_weld = ui.tab('Weld & Loading', icon='construction')  # NEW
                tab_env = ui.tab('Environment', icon='water_drop')
                tab_analysis = ui.tab('Analysis', icon='tune')
            
            with ui.tab_panels(tabs, value=tab_geo).classes('w-full').style('min-height: 350px'):
                # ===========================================================
                # GEOMETRY TAB
                # ===========================================================
                with ui.tab_panel(tab_geo):
                    self._build_view_fields(config, [
                        ('outer_diameter_mm', 'Outer Diameter (OD)', 'mm'),
                        ('wall_thickness_mm', 'Wall Thickness (WT)', 'mm'),
                    ])
                
                # ===========================================================
                # MATERIAL TAB
                # ===========================================================
                with ui.tab_panel(tab_mat):
                    with ui.column().classes('w-full gap-0'):
                        self._build_section_header('Pipe-Pipe (Weld B)')
                        self._build_view_fields(config, [
                            ('pp_yield_mpa', 'Yield Strength (σy)', 'MPa'),
                            ('pp_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
                            ('pp_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
                            ('pp_poisson_ratio', "Poisson's Ratio (ν)", ''),
                            ('pp_ctod_mm', 'CTOD (δmat)', 'mm'),
                        ])
                        
                        self._build_section_header('Pipe-Flange (Weld A/C)')
                        self._build_view_fields(config, [
                            ('pf_yield_mpa', 'Yield Strength (σy)', 'MPa'),
                            ('pf_ultimate_mpa', 'Ultimate Strength (σu)', 'MPa'),
                            ('pf_elastic_modulus_mpa', 'Elastic Modulus (E)', 'MPa'),
                            ('pf_poisson_ratio', "Poisson's Ratio (ν)", ''),
                            ('pf_ctod_mm', 'CTOD (δmat)', 'mm'),
                        ])
                
                # ===========================================================
                # SCF TAB
                # ===========================================================
                with ui.tab_panel(tab_scf):
                    with ui.column().classes('w-full gap-0'):
                        self._build_section_header('Pipe-Pipe (Weld B)')
                        self._build_view_fields(config, [
                            ('scf_pp_ktm', 'Membrane SCF (ktm)', ''),
                            ('scf_pp_ktb', 'Bending SCF (ktb)', ''),
                            ('scf_pp_ksr', 'Reference SCF (ksr)', ''),
                        ])
                        
                        self._build_section_header('Pipe-Flange (Weld A/C)')
                        self._build_view_fields(config, [
                            ('scf_pf_ktm', 'Membrane SCF (ktm)', ''),
                            ('scf_pf_ktb', 'Bending SCF (ktb)', ''),
                            ('scf_pf_ksr', 'Reference SCF (ksr)', ''),
                        ])
                
                # ===========================================================
                # WELD & LOADING TAB (NEW)
                # ===========================================================
                with ui.tab_panel(tab_weld):
                    with ui.column().classes('w-full gap-0'):
                        self._build_section_header('Weld Geometry')
                        self._build_view_fields(config, [
                            ('weld_attachment_length_mm', 'Attachment Length', 'mm'),
                            ('weld_hi_low_mm', 'Hi-Lo Misalignment', 'mm'),
                            ('weld_wt_tolerance_percent', 'WT Tolerance', '%'),
                        ])
                        
                        self._build_section_header('Reference Loads')
                        self._build_view_fields(config, [
                            ('ref_membrane_ratio_pp', 'Pm/σy (Pipe-Pipe)', ''),
                            ('ref_membrane_ratio_pf', 'Pm/σy (Pipe-Flange)', ''),
                            ('ref_bending_ratio', 'Pb/σy', ''),
                        ])
                        
                        self._build_section_header('FAD Constants')
                        self._build_view_fields(config, [
                            ('primary_membrane_mpa', 'Primary Membrane (Pm₀)', 'MPa'),
                            ('primary_bending_mpa', 'Primary Bending (Pb₀)', 'MPa'),
                            ('km_misalignment', 'Misalignment Factor (km)', ''),
                        ])
                
                # ===========================================================
                # ENVIRONMENT TAB (UPDATED - removed water_depth)
                # ===========================================================
                with ui.tab_panel(tab_env):
                    self._build_view_fields(config, [
                        ('environment', 'Environment Type', 'select'),
                        ('in_weld', 'Crack in Weld HAZ', 'switch'),
                        ('cathodic_protection', 'Cathodic Protection', 'select'),
                        # REMOVED: water_depth_ft - batch setting, not preset
                    ])
                
                # ===========================================================
                # ANALYSIS TAB (UPDATED - added Paris Law)
                # ===========================================================
                with ui.tab_panel(tab_analysis):
                    with ui.column().classes('w-full gap-0'):
                        self._build_section_header('Analysis Control')
                        self._build_view_fields(config, [
                            ('max_years', 'Maximum Years', 'years'),
                            ('n_increments', 'Increments per Bin', ''),
                            ('n_blocks', 'Blocks per Year', ''),
                            ('bs7910_version', 'BS7910 Version', 'select'),
                        ])
                        
                        self._build_section_header('Paris Law (blank = auto from environment)')
                        self._build_view_fields(config, [
                            ('paris_C1', 'C₁ Coefficient', ''),
                            ('paris_m1', 'm₁ Exponent', ''),
                            ('paris_C2', 'C₂ Coefficient', ''),
                            ('paris_m2', 'm₂ Exponent', ''),
                            ('paris_delta_K_th', 'ΔK Threshold', 'MPa√m'),
                            ('paris_delta_K_trans', 'ΔK Transition', 'MPa√m'),
                        ])
            
            with ui.row().classes('w-full justify-end mt-4'):
                ui.button('Close', on_click=dialog.close).props('flat')
        
        dialog.open()
    
    def _build_section_header(self, title: str):
        """Build a section header within a tab."""
        with ui.row().classes('w-full items-center gap-2 mt-4 mb-2'):
            ui.label(title).classes('text-sm font-bold text-primary')
            ui.element('div').classes('flex-grow h-px bg-gray-200')


    def _build_view_fields(self, config: Dict[str, Any], fields: list):
        """Build view-only field rows."""
        with ui.column().classes('w-full'):
            for field_id, label, suffix in fields:
                meta = FIELD_META.get(field_id, {})
                value = config.get(field_id, meta.get('default'))
                
                # Format display value
                if meta.get('type') == 'select':
                    display = meta.get('options', {}).get(value, str(value))
                elif meta.get('type') == 'switch':
                    display = 'Yes' if value else 'No'
                elif 'fmt' in meta:
                    try:
                        display = meta['fmt'] % value
                    except:
                        display = str(value)
                else:
                    display = str(value)
                
                # Build row
                with ui.row().classes('w-full justify-between items-center py-2 px-3 hover:bg-gray-50 rounded'):
                    ui.label(label).classes('text-sm text-gray-700')
                    with ui.row().classes('items-center gap-1'):
                        ui.label(display).classes('font-medium font-mono')
                        if suffix and suffix not in ('select', 'switch'):
                            ui.label(suffix).classes('text-xs text-gray-400')
    # =======================================================================
    # CREATE / EDIT DIALOG
    # =======================================================================
    
    def _show_create_dialog(self):
        """Show dialog to create new preset."""
        self._show_editor_dialog(None)
    
    def _show_edit_dialog(self, preset: Dict[str, Any]):
        """Show dialog to edit existing preset."""
        self._show_editor_dialog(preset)
    
    def _show_editor_dialog(self, preset: Optional[Dict[str, Any]]):
        """Unified create/edit dialog with tabs."""
        is_edit = preset is not None
        config = self._get_full_config(preset) if preset else dict(PRESET_DEFAULTS)
        
        field_inputs = {}
        
        with ui.dialog() as dialog, ui.card().classes('w-[700px] max-w-[95vw]').style('max-height: 90vh'):
            # Header
            title = f"Edit: {preset['name']}" if is_edit else 'Create New Preset'
            with ui.row().classes('w-full items-center justify-between mb-4'):
                ui.label(title).classes('text-xl font-bold')
                ui.button(icon='close', on_click=dialog.close).props('flat round dense')
            
            # Name & description
            with ui.row().classes('w-full gap-4 mb-4'):
                name_input = ui.input(
                    label='Preset Name',
                    value=preset['name'] if preset else ''
                ).classes('flex-grow').props('outlined dense')
                
                desc_input = ui.input(
                    label='Description (optional)',
                    value=preset.get('description', '') if preset else ''
                ).classes('flex-grow').props('outlined dense')
            
            ui.separator()
            
            # Tabs - UPDATED to match FIELD_CATEGORIES
            with ui.tabs().classes('w-full').props('align="justify" narrow-indicator outside-arrows mobile-arrows') as tabs:
                tab_geo = ui.tab('Geometry', icon='straighten')
                tab_mat = ui.tab('Material', icon='science')
                tab_scf = ui.tab('SCF', icon='show_chart')
                tab_weld = ui.tab('Weld & Loading', icon='construction')  # NEW
                tab_env = ui.tab('Environment', icon='water_drop')
                tab_analysis = ui.tab('Analysis', icon='tune')
            
            with ui.tab_panels(tabs, value=tab_geo).classes('w-full'):
                # ===========================================================
                # GEOMETRY TAB
                # ===========================================================
                with ui.tab_panel(tab_geo):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            field_inputs['outer_diameter_mm'] = self._build_edit_field(
                                'Outer Diameter (OD)', 'mm', config.get('outer_diameter_mm', 546.1), '%.2f'
                            )
                            field_inputs['wall_thickness_mm'] = self._build_edit_field(
                                'Wall Thickness (WT)', 'mm', config.get('wall_thickness_mm', 25.4), '%.2f'
                            )
                
                # ===========================================================
                # MATERIAL TAB
                # ===========================================================
                with ui.tab_panel(tab_mat):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            # Pipe-Pipe section
                            self._build_section_header('Pipe-Pipe (Weld B)')
                            field_inputs['pp_yield_mpa'] = self._build_edit_field(
                                'Yield Strength (σy)', 'MPa', config.get('pp_yield_mpa', 555), '%.0f'
                            )
                            field_inputs['pp_ultimate_mpa'] = self._build_edit_field(
                                'Ultimate Strength (σu)', 'MPa', config.get('pp_ultimate_mpa', 625), '%.0f'
                            )
                            field_inputs['pp_elastic_modulus_mpa'] = self._build_edit_field(
                                'Elastic Modulus (E)', 'MPa', config.get('pp_elastic_modulus_mpa', 207000), '%.0f'
                            )
                            field_inputs['pp_poisson_ratio'] = self._build_edit_field(
                                "Poisson's Ratio (ν)", '', config.get('pp_poisson_ratio', 0.3), '%.2f'
                            )
                            field_inputs['pp_ctod_mm'] = self._build_edit_field(
                                'CTOD (δmat)', 'mm', config.get('pp_ctod_mm', 0.254), '%.3f'
                            )
                            
                            # Pipe-Flange section
                            self._build_section_header('Pipe-Flange (Weld A/C)')
                            field_inputs['pf_yield_mpa'] = self._build_edit_field(
                                'Yield Strength (σy)', 'MPa', config.get('pf_yield_mpa', 529), '%.0f'
                            )
                            field_inputs['pf_ultimate_mpa'] = self._build_edit_field(
                                'Ultimate Strength (σu)', 'MPa', config.get('pf_ultimate_mpa', 691), '%.0f'
                            )
                            field_inputs['pf_elastic_modulus_mpa'] = self._build_edit_field(
                                'Elastic Modulus (E)', 'MPa', config.get('pf_elastic_modulus_mpa', 207000), '%.0f'
                            )
                            field_inputs['pf_poisson_ratio'] = self._build_edit_field(
                                "Poisson's Ratio (ν)", '', config.get('pf_poisson_ratio', 0.3), '%.2f'
                            )
                            field_inputs['pf_ctod_mm'] = self._build_edit_field(
                                'CTOD (δmat)', 'mm', config.get('pf_ctod_mm', 0.254), '%.3f'
                            )
                
                # ===========================================================
                # SCF TAB
                # ===========================================================
                with ui.tab_panel(tab_scf):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            # Pipe-Pipe
                            self._build_section_header('Pipe-Pipe (Weld B)')
                            field_inputs['scf_pp_ktm'] = self._build_edit_field(
                                'Membrane SCF (ktm)', '', config.get('scf_pp_ktm', 1.1), '%.2f'
                            )
                            field_inputs['scf_pp_ktb'] = self._build_edit_field(
                                'Bending SCF (ktb)', '', config.get('scf_pp_ktb', 1.0), '%.2f'
                            )
                            field_inputs['scf_pp_ksr'] = self._build_edit_field(
                                'Reference SCF (ksr)', '', config.get('scf_pp_ksr', 1.1), '%.2f'
                            )
                            
                            # Pipe-Flange
                            self._build_section_header('Pipe-Flange (Weld A/C)')
                            field_inputs['scf_pf_ktm'] = self._build_edit_field(
                                'Membrane SCF (ktm)', '', config.get('scf_pf_ktm', 1.1), '%.2f'
                            )
                            field_inputs['scf_pf_ktb'] = self._build_edit_field(
                                'Bending SCF (ktb)', '', config.get('scf_pf_ktb', 1.0), '%.2f'
                            )
                            field_inputs['scf_pf_ksr'] = self._build_edit_field(
                                'Reference SCF (ksr)', '', config.get('scf_pf_ksr', 1.1), '%.2f'
                            )
                
                # ===========================================================
                # WELD & LOADING TAB (NEW)
                # ===========================================================
                with ui.tab_panel(tab_weld):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            # Weld Geometry
                            self._build_section_header('Weld Geometry')
                            field_inputs['weld_attachment_length_mm'] = self._build_edit_field(
                                'Attachment Length', 'mm', config.get('weld_attachment_length_mm', 10.0), '%.1f'
                            )
                            field_inputs['weld_hi_low_mm'] = self._build_edit_field(
                                'Hi-Lo Misalignment', 'mm', config.get('weld_hi_low_mm', 1.0), '%.1f'
                            )
                            field_inputs['weld_wt_tolerance_percent'] = self._build_edit_field(
                                'WT Tolerance', '%', config.get('weld_wt_tolerance_percent', 0.0), '%.1f'
                            )
                            
                            # Reference Loads
                            self._build_section_header('Reference Loads')
                            field_inputs['ref_membrane_ratio_pp'] = self._build_edit_field(
                                'Pm/σy Ratio (Pipe-Pipe)', '', config.get('ref_membrane_ratio_pp', 0.80), '%.2f'
                            )
                            field_inputs['ref_membrane_ratio_pf'] = self._build_edit_field(
                                'Pm/σy Ratio (Pipe-Flange)', '', config.get('ref_membrane_ratio_pf', 0.67), '%.2f'
                            )
                            field_inputs['ref_bending_ratio'] = self._build_edit_field(
                                'Pb/σy Ratio', '', config.get('ref_bending_ratio', 0.0), '%.2f'
                            )
                            
                            # FAD Constants
                            self._build_section_header('FAD Constants (blank = use defaults)')
                            field_inputs['primary_membrane_mpa'] = self._build_edit_field(
                                'Primary Membrane (Pm₀)', 'MPa', config.get('primary_membrane_mpa'), '%.1f'
                            )
                            field_inputs['primary_bending_mpa'] = self._build_edit_field(
                                'Primary Bending (Pb₀)', 'MPa', config.get('primary_bending_mpa'), '%.1f'
                            )
                            field_inputs['km_misalignment'] = self._build_edit_field(
                                'Misalignment Factor (km)', '', config.get('km_misalignment'), '%.3f'
                            )
                
                # ===========================================================
                # ENVIRONMENT TAB (UPDATED - removed water_depth)
                # ===========================================================
                with ui.tab_panel(tab_env):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            field_inputs['environment'] = self._build_edit_select(
                                'Environment Type',
                                {'AIR': 'Air', 'MARINE': 'Marine'},
                                config.get('environment', 'MARINE')
                            )
                            field_inputs['in_weld'] = self._build_edit_switch(
                                'Crack in Weld HAZ',
                                config.get('in_weld', True)
                            )
                            field_inputs['cathodic_protection'] = self._build_edit_select(
                                'Cathodic Protection',
                                {'FREE': 'Free Corrosion', '-850': '-850 mV', '-1100': '-1100 mV'},
                                config.get('cathodic_protection', '-850')
                            )
                            # REMOVED: water_depth_ft - batch setting, not preset
                
                # ===========================================================
                # ANALYSIS TAB (UPDATED - added Paris Law)
                # ===========================================================
                with ui.tab_panel(tab_analysis):
                    with ui.scroll_area().classes('w-full').style('height: 300px'):
                        with ui.column().classes('w-full p-2'):
                            # Control
                            self._build_section_header('Analysis Control')
                            field_inputs['max_years'] = self._build_edit_field(
                                'Maximum Years', 'years', config.get('max_years', 60), '%.0f'
                            )
                            field_inputs['n_increments'] = self._build_edit_field(
                                'Increments per Bin', '', config.get('n_increments', 1), '%.0f'
                            )
                            field_inputs['n_blocks'] = self._build_edit_field(
                                'Blocks per Year', '', config.get('n_blocks', 1), '%.0f'
                            )
                            field_inputs['bs7910_version'] = self._build_edit_select(
                                'BS7910 Version',
                                {2005: '2005', 2015: '2015'},
                                config.get('bs7910_version', 2015)
                            )
                            
                            # Paris Law
                            self._build_section_header('Paris Law (blank = auto from environment)')
                            field_inputs['paris_C1'] = self._build_edit_field(
                                'C₁ Coefficient', '', config.get('paris_C1'), '%.2e'
                            )
                            field_inputs['paris_m1'] = self._build_edit_field(
                                'm₁ Exponent', '', config.get('paris_m1'), '%.2f'
                            )
                            field_inputs['paris_C2'] = self._build_edit_field(
                                'C₂ Coefficient', '', config.get('paris_C2'), '%.2e'
                            )
                            field_inputs['paris_m2'] = self._build_edit_field(
                                'm₂ Exponent', '', config.get('paris_m2'), '%.2f'
                            )
                            field_inputs['paris_delta_K_th'] = self._build_edit_field(
                                'ΔK Threshold', 'MPa√m', config.get('paris_delta_K_th'), '%.2f'
                            )
                            field_inputs['paris_delta_K_trans'] = self._build_edit_field(
                                'ΔK Transition', 'MPa√m', config.get('paris_delta_K_trans'), '%.2f'
                            )
            
            ui.separator()
            
            # Footer
            with ui.row().classes('w-full justify-between mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def save():
                    name = name_input.value.strip()
                    if not name:
                        ui.notify('Name is required', type='warning')
                        return
                    
                    # Collect all field values
                    new_config = {}
                    for fid, inp in field_inputs.items():
                        new_config[fid] = inp.value
                    
                    if is_edit:
                        await self.handlers.on_update_preset(
                            preset['id'], name, desc_input.value, new_config
                        )
                    else:
                        await self.handlers.on_create_preset(
                            name, desc_input.value, new_config
                        )
                    
                    dialog.close()
                    self.refresh()
                
                ui.button(
                    'Update' if is_edit else 'Create',
                    icon='save',
                    on_click=save
                ).props('unelevated color=primary')
        
        dialog.open()

    def _build_edit_field(self, label: str, suffix: str, value: Any, fmt: str = '%.2f'):
        """Build an edit field row with label on left, input on right."""
        with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
            ui.label(label).classes('text-sm text-gray-700')
            with ui.row().classes('items-center'):
                inp = ui.number(
                    value=value,
                    format=fmt
                ).classes('w-32').props('outlined dense')
                # Always reserve space for suffix to keep alignment
                ui.label(suffix if suffix else '').classes('text-xs text-gray-400 w-12 text-right')
        return inp


    def _build_edit_select(self, label: str, options: dict, value: Any):
        """Build a select field row with label on left, select on right."""
        with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
            ui.label(label).classes('text-sm text-gray-700')
            with ui.row().classes('items-center'):
                inp = ui.select(
                    options=options,
                    value=value
                ).classes('w-40').props('outlined dense')
                # Reserve space to match other fields
                ui.label('').classes('w-12')
        return inp


    def _build_edit_switch(self, label: str, value: bool):
        """Build a boolean field row with label on left, select on right."""
        with ui.row().classes('w-full justify-between items-center py-1 px-2 hover:bg-gray-50 rounded'):
            ui.label(label).classes('text-sm text-gray-700')
            with ui.row().classes('items-center'):
                inp = ui.select(
                    options={True: 'Yes', False: 'No'},
                    value=value
                ).classes('w-40').props('outlined dense')
                ui.label('').classes('w-12')
        return inp
    
    def _create_field_input(self, field_id: str, meta: Dict[str, Any], value: Any):
        """Create appropriate input widget for a field."""
        label = meta.get('label', field_id)
        suffix = meta.get('suffix', '')
        field_type = meta.get('type', 'number')
        
        if field_type == 'select':
            return ui.select(
                label=label,
                options=meta.get('options', {}),
                value=value
            ).classes('w-full').props('dense')
        
        elif field_type == 'switch':
            with ui.row().classes('w-full items-center justify-between'):
                ui.label(label).classes('text-sm')
                sw = ui.switch('', value=value)
            return sw
        
        else:  # number
            return ui.number(
                label=f"{label} ({suffix})" if suffix else label,
                value=value,
                format=meta.get('fmt', '%.2f')
            ).classes('w-full').props('dense')
    
    def _get_full_config(self, preset: Dict[str, Any]) -> Dict[str, Any]:
        """Get preset config merged with defaults."""
        config = dict(PRESET_DEFAULTS)
        try:
            saved = json.loads(preset.get('config_json', '{}'))
            config.update(saved)
        except:
            pass
        return config
    
    # =======================================================================
    # DELETE CONFIRMATION
    # =======================================================================
    
    def _confirm_delete(self, preset_id: str, name: str):
        """Show delete confirmation."""
        with ui.dialog() as dialog, ui.card().classes('w-72'):
            ui.label('Delete Preset?').classes('text-lg font-bold')
            ui.label(f'Delete "{name}"?').classes('text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Cancel', on_click=dialog.close).props('flat')
                
                async def do_delete():
                    await self.handlers.on_delete_preset(preset_id)
                    dialog.close()
                    self._selected_preset_id = None
                    self.refresh()
                
                ui.button('Delete', icon='delete', on_click=do_delete).props(
                    'unelevated color=negative'
                )
        
        dialog.open()
    
    def refresh(self):
        """Refresh panel."""
        self._rebuild()