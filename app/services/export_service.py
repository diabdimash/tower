# # app/services/export_service.py
# from pathlib import Path
# import json
# from datetime import datetime
# from openpyxl import Workbook
# from openpyxl.styles import Font, PatternFill, Alignment
# from openpyxl.utils import get_column_letter

# class ExportService:
#     def __init__(self, batch_service):
#         self.batch_service = batch_service
    
#     def export_batch_to_excel(self, batch_id: str, output_path: Path = None) -> Path:
#         """Export batch results to Excel with formatting."""
#         # Get the full batch data with items
#         batch = self.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")
        
#         # Default output path
#         if not output_path:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             output_path = Path(f"batch_export_{batch['name']}_{timestamp}.xlsx")
        
#         wb = Workbook()
        
#         # Create summary sheet
#         self._create_summary_sheet(wb.active, batch)
        
#         # Save
#         wb.save(output_path)
#         return output_path
    
#     def _create_summary_sheet(self, ws, batch):
#         """Create summary overview sheet."""
#         ws.title = "Summary"
        
#         # Header styling
#         header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Batch info
#         ws['A1'] = "Batch Export Report"
#         ws['A1'].font = Font(size=16, bold=True)
        
#         ws['A3'] = "Batch Name:"
#         ws['B3'] = batch.get('name', 'Unknown')
#         ws['A4'] = "Created:"
#         ws['B4'] = batch.get('created_at', '')[:19] if batch.get('created_at') else ''
#         ws['A5'] = "Total Files:"
#         ws['B5'] = batch.get('total_files', 0)
#         ws['A6'] = "Completed:"
#         ws['B6'] = batch.get('complete_files', 0)
        
#         # Results table header
#         headers = ['File', 'Status', 'Burst Life (years)', 'Collapse Life (years)', 
#                 'CF Bottom (years)', 'CF Top (years)', 'Min Life (years)']
        
#         row = 9
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center')
        
#         # Get items
#         items = batch.get('items', [])
        
#         # Results data
#         for item in items:
#             if isinstance(item, str):
#                 continue
            
#             row += 1
#             ws.cell(row=row, column=1).value = item.get('filename', 'Unknown')
#             ws.cell(row=row, column=2).value = item.get('status', 'pending').upper()
            
#             # Parse results_summary if it's a JSON string
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 # Parse JSON string if needed
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 # Use the actual field names from your data
#                 ws.cell(row=row, column=3).value = summary.get('burst_rl', '')
#                 ws.cell(row=row, column=4).value = summary.get('collapse_rl', '')
#                 ws.cell(row=row, column=5).value = summary.get('cf_bottom_rl', '')
#                 ws.cell(row=row, column=6).value = summary.get('cf_top_rl', '')
#                 ws.cell(row=row, column=7).value = summary.get('min_rl', '')
        
#         # Auto-size columns
#         for col in range(1, 8):
#             ws.column_dimensions[get_column_letter(col)].width = 15
    
#     def _create_results_sheet(self, ws, batch):
#         """Create detailed results sheet."""
#         # Headers
#         headers = [
#             'File', 'Status', 'Pipe Type', 'External Dia (in)', 'Internal Dia (in)',
#             'Wall Thickness (in)', 'Corrosion Rate (mm/yr)', 'Years Service',
#             'Burst Life', 'Collapse Life', 'CF Bottom', 'CF Top', 'Min Life'
#         ]
        
#         # Style
#         header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Write headers
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
        
#         # Write data
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
                
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=2).value = item.get('status', '')
            
#             if item.get('status') == 'complete':
#                 # Get preset inputs
#                 preset_name = item.get('preset_name', 'default')
#                 preset = self.batch_service.get_preset(batch['id'], preset_name)
                
#                 if preset:
#                     ws.cell(row=row, column=3).value = preset.get('pipe_type', '')
#                     ws.cell(row=row, column=4).value = preset.get('external_diameter_in', '')
#                     ws.cell(row=row, column=5).value = preset.get('internal_diameter_in', '')
#                     ws.cell(row=row, column=6).value = preset.get('nominal_wall_in', '')
#                     ws.cell(row=row, column=7).value = preset.get('corrosion_rate_lml_mm_per_yr', '')
#                     ws.cell(row=row, column=8).value = preset.get('years_service', '')
                
#                 # Parse and use results
#                 if item.get('results_summary'):
#                     summary = item['results_summary']
                    
#                     # Parse JSON if needed
#                     if isinstance(summary, str):
#                         try:
#                             summary = json.loads(summary)
#                         except:
#                             continue
                    
#                     ws.cell(row=row, column=9).value = summary.get('burst_rl', '')
#                     ws.cell(row=row, column=10).value = summary.get('collapse_rl', '')
#                     ws.cell(row=row, column=11).value = summary.get('cf_bottom_rl', '')
#                     ws.cell(row=row, column=12).value = summary.get('cf_top_rl', '')
#                     ws.cell(row=row, column=13).value = summary.get('min_rl', '')
            
#             row += 1
        
#         # Auto-size columns
#         for col in range(1, 14):
#             ws.column_dimensions[get_column_letter(col)].width = 12
    
#     def _create_detail_sheet(self, ws, item):
#         """Create detailed sheet for individual item."""
#         # Add full results details if needed
#         pass
    
#     def _safe_sheet_name(self, name: str) -> str:
#         """Create Excel-safe sheet name."""
#         # Remove invalid characters and limit length
#         invalid_chars = ['\\', '/', '*', '[', ']', ':', '?']
#         for char in invalid_chars:
#             name = name.replace(char, '_')
#         return name[:31]  # Excel sheet name limit



# # app/services/export_service.py
# from pathlib import Path
# import json
# from datetime import datetime
# from openpyxl import Workbook
# from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
# from openpyxl.utils import get_column_letter

# class ExportService:
#     def __init__(self, batch_service):
#         self.batch_service = batch_service
    
#     def export_batch_to_excel(self, batch_id: str, output_path: Path = None) -> Path:
#         """Export batch results to Excel with formatting."""
#         batch = self.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")
        
#         if not output_path:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch.get('name', 'batch'))
#             output_path = Path(f"{safe_name}_export_{timestamp}.xlsx")
        
#         wb = Workbook()
        
#         # Create sheets
#         self._create_summary_sheet(wb.active, batch)
#         self._create_results_sheet(wb.create_sheet("Detailed Results"), batch)
#         self._create_inputs_sheet(wb.create_sheet("Input Parameters"), batch)
        
#         wb.save(output_path)
#         return output_path
    
#     def _create_summary_sheet(self, ws, batch):
#         """Create summary overview sheet with key inputs and results."""
#         ws.title = "Summary"
        
#         # Header styling
#         title_font = Font(size=16, bold=True, color="1F4E78")
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Batch info section
#         ws['A1'] = "Batch Export Report"
#         ws['A1'].font = title_font
#         ws.merge_cells('A1:D1')
        
#         ws['A3'] = "Batch Information"
#         ws['A3'].font = Font(bold=True, size=12)
        
#         info_data = [
#             ('Batch Name:', batch.get('name', 'Unknown')),
#             ('Description:', batch.get('description', '')),
#             ('Created:', batch.get('created_at', '')[:19] if batch.get('created_at') else ''),
#             ('Total Files:', len(batch.get('items', []))),
#             ('Completed:', sum(1 for i in batch.get('items', []) if i.get('status') == 'complete')),
#             ('Errors:', sum(1 for i in batch.get('items', []) if i.get('status') == 'error')),
#             ('Pending:', sum(1 for i in batch.get('items', []) if i.get('status') == 'pending')),
#         ]
        
#         for idx, (label, value) in enumerate(info_data, start=4):
#             ws.cell(row=idx, column=1).value = label
#             ws.cell(row=idx, column=1).font = Font(bold=True)
#             ws.cell(row=idx, column=2).value = value
        
#         # Quick results summary table
#         row = len(info_data) + 6
#         ws.cell(row=row, column=1).value = "Results Summary"
#         ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
#         row += 1
        
#         # ✅ Extended headers with corrosion rate, min real, and sensitivity
#         headers = [
#             'File', 'Status', 'Configuration',
#             'Corr Rate\n(mm/yr)', 'Min Real\n(mm)',  # ✅ Added
#             'Collapse RL', 'Burst RL', 
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',  # ✅ Sensitivity
#             'Min RL'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         # Data rows
#         items = batch.get('items', [])
#         for item in items:
#             if isinstance(item, str):
#                 continue
            
#             row += 1
#             ws.cell(row=row, column=1).value = item.get('filename', 'Unknown')
            
#             # Status with color
#             status_cell = ws.cell(row=row, column=2)
#             status = item.get('status', 'pending').upper()
#             status_cell.value = status
            
#             if status == 'COMPLETE':
#                 status_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                 status_cell.font = Font(color="006100")
#             elif status == 'ERROR':
#                 status_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                 status_cell.font = Font(color="9C0006")
#             elif status == 'PENDING':
#                 status_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                 status_cell.font = Font(color="9C5700")
            
#             # Configuration and inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
#             # ✅ Input parameters
#             corr_rate_cell = ws.cell(row=row, column=4)
#             corr_rate_cell.value = preset.get('corrosion_rate_lml_mm_per_yr')
#             if corr_rate_cell.value is not None:
#                 corr_rate_cell.number_format = '0.000'
#                 corr_rate_cell.alignment = Alignment(horizontal='right')
            
#             min_real_cell = ws.cell(row=row, column=5)
#             min_real_cell.value = preset.get('minimum_real_value_mm')
#             if min_real_cell.value is not None:
#                 min_real_cell.number_format = '0.000'
#                 min_real_cell.alignment = Alignment(horizontal='right')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 # ✅ All result columns (shifted by 2 due to new input columns)
#                 ws.cell(row=row, column=6).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=7).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=8).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=9).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=10).value = summary.get('cf_bottom_sens_rl')  # ✅ Sensitivity
#                 ws.cell(row=row, column=11).value = summary.get('cf_top_sens_rl')    # ✅ Sensitivity
#                 ws.cell(row=row, column=12).value = summary.get('min_rl')
                
#                 # Format result numbers
#                 for col in range(6, 13):
#                     cell = ws.cell(row=row, column=col)
#                     if cell.value is not None:
#                         cell.number_format = '0.0'
#                         cell.alignment = Alignment(horizontal='right')
        
#         # Auto-size columns
#         for col in range(1, 13):
#             ws.column_dimensions[get_column_letter(col)].width = 13
        
#         # Specific widths
#         ws.column_dimensions['A'].width = 30  # Filename wider
#         ws.column_dimensions['C'].width = 25  # Configuration wider
#         ws.column_dimensions['D'].width = 11  # Corr Rate
#         ws.column_dimensions['E'].width = 11  # Min Real
        
#         # Freeze header row and filename column
#         ws.freeze_panes = f'B{info_data.__len__() + 8}'  # Freeze at data start
    
#     def _create_results_sheet(self, ws, batch):
#         """Create detailed results sheet with all parameters."""
#         ws.title = "Detailed Results"
        
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
#         thin_border = Border(
#             left=Side(style='thin'),
#             right=Side(style='thin'),
#             top=Side(style='thin'),
#             bottom=Side(style='thin')
#         )
        
#         # ✅ Comprehensive headers
#         headers = [
#             'File', 'Status', 'Configuration',
#             'OD (in)', 'ID (in)', 'Thickness (in)',
#             'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service',
#             'Start Column', 's (mm)',
#             'Collapse RL', 'Burst RL',
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',
#             'Min RL'
#         ]
        
#         # Write headers
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
#             cell.border = thin_border
        
#         # Write data
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=2).value = item.get('status', '').upper()
            
#             # Get preset inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
#             ws.cell(row=row, column=4).value = preset.get('external_diameter_in')
#             ws.cell(row=row, column=5).value = preset.get('internal_diameter_in')
#             ws.cell(row=row, column=6).value = preset.get('nominal_wall_in')
#             ws.cell(row=row, column=7).value = preset.get('corrosion_rate_lml_mm_per_yr')
#             ws.cell(row=row, column=8).value = preset.get('minimum_real_value_mm')
#             ws.cell(row=row, column=9).value = preset.get('years_service')
#             ws.cell(row=row, column=10).value = preset.get('start_column')
#             ws.cell(row=row, column=11).value = preset.get('s_mm')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 ws.cell(row=row, column=12).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=13).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=14).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=15).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=16).value = summary.get('cf_bottom_sens_rl')
#                 ws.cell(row=row, column=17).value = summary.get('cf_top_sens_rl')
#                 ws.cell(row=row, column=18).value = summary.get('min_rl')
            
#             # Apply borders and formatting
#             for col in range(1, len(headers) + 1):
#                 cell = ws.cell(row=row, column=col)
#                 cell.border = thin_border
                
#                 # Format numbers
#                 if col >= 4 and cell.value is not None:
#                     try:
#                         float(cell.value)
#                         cell.number_format = '0.000' if col <= 11 else '0.0'
#                         cell.alignment = Alignment(horizontal='right')
#                     except:
#                         pass
            
#             row += 1
        
#         # Auto-size columns
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 12
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['C'].width = 25
    
#     def _create_inputs_sheet(self, ws, batch):
#         """Create sheet showing all input parameters used."""
#         ws.title = "Input Parameters"
        
#         header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Comprehensive input parameters
#         headers = [
#             'File', 'Configuration',
#             'Pipe Type', 'Joint Type', 'Riser Model',
#             'External Dia (in)', 'Internal Dia (in)', 'Wall Thickness (in)',
#             'Corrosion Rate LML (mm/yr)', 'Years in Service',
#             'Min Real Value (mm)', 'Start Column', 's (mm)',
#             'Axial Tension (kips)', 'Bending My (ft-kips)',
#             'Collapse Pressure (psi)',
#             'Top Internal Pressure (psi)',
#             'VM Top Tension (kips)', 'VM Top Bending (ft-kips)',
#             'VM Bottom Tension (kips)', 'VM Bottom Bending (ft-kips)', 'VM Bottom Pressure (psi)',
#             'Run Burst', 'Run Collapse', 'Run CF Bottom', 'Run CF Top', 'Sensitivity Analysis'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
            
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             col = 2
#             ws.cell(row=row, column=col).value = preset.get('config_display', 'Custom'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('pipe_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('joint_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('riser_model', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('external_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('internal_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('nominal_wall_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('corrosion_rate_lml_mm_per_yr'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('years_service'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('minimum_real_value_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('start_column'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('s_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('axial_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('bending_my_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('collapse_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('top_internal_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_burst', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_collapse', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_bottom', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_top', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_sensitivity', False) else 'No'; col += 1
            
#             row += 1
        
#         # Auto-size
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 15
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['B'].width = 25



# # app/services/export_service.py
# from pathlib import Path
# import json
# from datetime import datetime
# from openpyxl import Workbook
# from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
# from openpyxl.utils import get_column_letter

# from app.utils.cleanliness import calculate_cleanliness


# class ExportService:
#     def __init__(self, batch_service, datasets=None):
#         self.batch_service = batch_service
#         self.datasets = datasets
    
#     def export_batch_to_excel(self, batch_id: str, output_path: Path = None) -> Path:
#         """Export batch results to Excel with formatting."""
#         batch = self.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")
        
#         if not output_path:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch.get('name', 'batch'))
#             output_path = Path(f"{safe_name}_export_{timestamp}.xlsx")
        
#         wb = Workbook()
        
#         # Create sheets
#         self._create_summary_sheet(wb.active, batch)
#         self._create_results_sheet(wb.create_sheet("Detailed Results"), batch)
#         self._create_inputs_sheet(wb.create_sheet("Input Parameters"), batch)
#         self._create_cleanliness_sheet(wb.create_sheet("Data Cleanliness"), batch)
        
#         wb.save(output_path)
#         return output_path
    
#     def _get_item_cleanliness(self, item, preset):
#         """Calculate cleanliness for a single item."""
#         if not self.datasets:
#             return None
        
#         try:
#             dataset = self.datasets.get(item['dataset_id'])
#             grid = dataset.df.iloc[:, 1:].values.tolist()
            
#             nominal_in = preset.get('nominal_wall_in')
#             nominal_mm = nominal_in * 25.4 if nominal_in else None
#             min_real_mm = preset.get('minimum_real_value_mm')
            
#             stats = calculate_cleanliness(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm)
#             return stats
#         except Exception as e:
#             print(f"Error calculating cleanliness for {item.get('filename', 'unknown')}: {e}")
#             return None
    
#     def _create_summary_sheet(self, ws, batch):
#         """Create summary overview sheet with key inputs and results."""
#         ws.title = "Summary"
        
#         # Header styling
#         title_font = Font(size=16, bold=True, color="1F4E78")
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Batch info section
#         ws['A1'] = "Batch Export Report"
#         ws['A1'].font = title_font
#         ws.merge_cells('A1:D1')
        
#         ws['A3'] = "Batch Information"
#         ws['A3'].font = Font(bold=True, size=12)
        
#         info_data = [
#             ('Batch Name:', batch.get('name', 'Unknown')),
#             ('Description:', batch.get('description', '')),
#             ('Created:', batch.get('created_at', '')[:19] if batch.get('created_at') else ''),
#             ('Total Files:', len(batch.get('items', []))),
#             ('Completed:', sum(1 for i in batch.get('items', []) if i.get('status') == 'complete')),
#             ('Errors:', sum(1 for i in batch.get('items', []) if i.get('status') == 'error')),
#             ('Pending:', sum(1 for i in batch.get('items', []) if i.get('status') == 'pending')),
#         ]
        
#         for idx, (label, value) in enumerate(info_data, start=4):
#             ws.cell(row=idx, column=1).value = label
#             ws.cell(row=idx, column=1).font = Font(bold=True)
#             ws.cell(row=idx, column=2).value = value
        
#         # Quick results summary table
#         row = len(info_data) + 6
#         ws.cell(row=row, column=1).value = "Results Summary"
#         ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
#         row += 1
        
#         # Extended headers with cleanliness
#         headers = [
#             'File', 'Status', 'Configuration',
#             'Cleanliness\n(%)', 'Valid\nCells',
#             'Corr Rate\n(mm/yr)', 'Min Real\n(mm)',
#             'Collapse RL', 'Burst RL', 
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',
#             'Min RL'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         # Data rows
#         items = batch.get('items', [])
#         for item in items:
#             if isinstance(item, str):
#                 continue
            
#             row += 1
#             ws.cell(row=row, column=1).value = item.get('filename', 'Unknown')
            
#             # Status with color
#             status_cell = ws.cell(row=row, column=2)
#             status = item.get('status', 'pending').upper()
#             status_cell.value = status
            
#             if status == 'COMPLETE':
#                 status_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                 status_cell.font = Font(color="006100")
#             elif status == 'ERROR':
#                 status_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                 status_cell.font = Font(color="9C0006")
#             elif status == 'PENDING':
#                 status_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                 status_cell.font = Font(color="9C5700")
            
#             # Configuration and inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
#             # Cleanliness data
#             stats = self._get_item_cleanliness(item, preset)
#             if stats:
#                 cleanliness_cell = ws.cell(row=row, column=4)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
#                 cleanliness_cell.alignment = Alignment(horizontal='center')
                
#                 # Color based on cleanliness level
#                 if stats.final_cleanliness_pct >= 90:
#                     cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="006100", bold=True)
#                 elif stats.final_cleanliness_pct >= 70:
#                     cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C5700", bold=True)
#                 else:
#                     cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C0006", bold=True)
                
#                 ws.cell(row=row, column=5).value = stats.valid_cells
#                 ws.cell(row=row, column=5).alignment = Alignment(horizontal='right')
            
#             # Input parameters
#             corr_rate_cell = ws.cell(row=row, column=6)
#             corr_rate_cell.value = preset.get('corrosion_rate_lml_mm_per_yr')
#             if corr_rate_cell.value is not None:
#                 corr_rate_cell.number_format = '0.000'
#                 corr_rate_cell.alignment = Alignment(horizontal='right')
            
#             min_real_cell = ws.cell(row=row, column=7)
#             min_real_cell.value = preset.get('minimum_real_value_mm')
#             if min_real_cell.value is not None:
#                 min_real_cell.number_format = '0.000'
#                 min_real_cell.alignment = Alignment(horizontal='right')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 ws.cell(row=row, column=8).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=9).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=10).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=11).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=12).value = summary.get('cf_bottom_sens_rl')
#                 ws.cell(row=row, column=13).value = summary.get('cf_top_sens_rl')
#                 ws.cell(row=row, column=14).value = summary.get('min_rl')
                
#                 # Format result numbers
#                 for col in range(8, 15):
#                     cell = ws.cell(row=row, column=col)
#                     if cell.value is not None:
#                         cell.number_format = '0.0'
#                         cell.alignment = Alignment(horizontal='right')
        
#         # Auto-size columns
#         for col in range(1, 15):
#             ws.column_dimensions[get_column_letter(col)].width = 13
        
#         # Specific widths
#         ws.column_dimensions['A'].width = 30  # Filename wider
#         ws.column_dimensions['C'].width = 25  # Configuration wider
#         ws.column_dimensions['D'].width = 12  # Cleanliness
#         ws.column_dimensions['E'].width = 10  # Valid Cells
#         ws.column_dimensions['F'].width = 11  # Corr Rate
#         ws.column_dimensions['G'].width = 11  # Min Real
        
#         # Freeze header row
#         ws.freeze_panes = f'B{len(info_data) + 8}'
    
#     def _create_results_sheet(self, ws, batch):
#         """Create detailed results sheet with all parameters."""
#         ws.title = "Detailed Results"
        
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
#         thin_border = Border(
#             left=Side(style='thin'),
#             right=Side(style='thin'),
#             top=Side(style='thin'),
#             bottom=Side(style='thin')
#         )
        
#         # Comprehensive headers with cleanliness
#         headers = [
#             'File', 'Status', 'Configuration',
#             'Cleanliness (%)', 'Valid Cells',
#             'OD (in)', 'ID (in)', 'Thickness (in)',
#             'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service',
#             'Start Column', 's (mm)',
#             'Collapse RL', 'Burst RL',
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',
#             'Min RL'
#         ]
        
#         # Write headers
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
#             cell.border = thin_border
        
#         # Write data
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=2).value = item.get('status', '').upper()
            
#             # Get preset inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
#             # Cleanliness data
#             stats = self._get_item_cleanliness(item, preset)
#             if stats:
#                 cleanliness_cell = ws.cell(row=row, column=4)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
                
#                 ws.cell(row=row, column=5).value = stats.valid_cells
            
#             ws.cell(row=row, column=6).value = preset.get('external_diameter_in')
#             ws.cell(row=row, column=7).value = preset.get('internal_diameter_in')
#             ws.cell(row=row, column=8).value = preset.get('nominal_wall_in')
#             ws.cell(row=row, column=9).value = preset.get('corrosion_rate_lml_mm_per_yr')
#             ws.cell(row=row, column=10).value = preset.get('minimum_real_value_mm')
#             ws.cell(row=row, column=11).value = preset.get('years_service')
#             ws.cell(row=row, column=12).value = preset.get('start_column')
#             ws.cell(row=row, column=13).value = preset.get('s_mm')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 ws.cell(row=row, column=14).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=15).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=16).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=17).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=18).value = summary.get('cf_bottom_sens_rl')
#                 ws.cell(row=row, column=19).value = summary.get('cf_top_sens_rl')
#                 ws.cell(row=row, column=20).value = summary.get('min_rl')
            
#             # Apply borders and formatting
#             for col in range(1, len(headers) + 1):
#                 cell = ws.cell(row=row, column=col)
#                 cell.border = thin_border
                
#                 # Format numbers
#                 if col >= 4 and cell.value is not None:
#                     try:
#                         float(cell.value)
#                         if col == 4:  # Cleanliness
#                             cell.number_format = '0.0'
#                         elif col == 5:  # Valid cells
#                             cell.number_format = '0'
#                         elif col <= 13:  # Input params
#                             cell.number_format = '0.000'
#                         else:  # Results
#                             cell.number_format = '0.0'
#                         cell.alignment = Alignment(horizontal='right')
#                     except:
#                         pass
            
#             row += 1
        
#         # Auto-size columns
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 12
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['C'].width = 25
    
#     def _create_inputs_sheet(self, ws, batch):
#         """Create sheet showing all input parameters used."""
#         ws.title = "Input Parameters"
        
#         header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Comprehensive input parameters
#         headers = [
#             'File', 'Configuration',
#             'Pipe Type', 'Joint Type', 'Riser Model',
#             'External Dia (in)', 'Internal Dia (in)', 'Wall Thickness (in)',
#             'Corrosion Rate LML (mm/yr)', 'Years in Service',
#             'Min Real Value (mm)', 'Start Column', 's (mm)',
#             'Axial Tension (kips)', 'Bending My (ft-kips)',
#             'Collapse Pressure (psi)',
#             'Top Internal Pressure (psi)',
#             'VM Top Tension (kips)', 'VM Top Bending (ft-kips)',
#             'VM Bottom Tension (kips)', 'VM Bottom Bending (ft-kips)', 'VM Bottom Pressure (psi)',
#             'Run Burst', 'Run Collapse', 'Run CF Bottom', 'Run CF Top', 'Sensitivity Analysis'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
            
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             col = 2
#             ws.cell(row=row, column=col).value = preset.get('config_display', 'Custom'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('pipe_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('joint_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('riser_model', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('external_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('internal_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('nominal_wall_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('corrosion_rate_lml_mm_per_yr'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('years_service'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('minimum_real_value_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('start_column'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('s_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('axial_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('bending_my_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('collapse_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('top_internal_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_burst', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_collapse', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_bottom', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_top', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_sensitivity', False) else 'No'; col += 1
            
#             row += 1
        
#         # Auto-size
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 15
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['B'].width = 25
    
#     def _create_cleanliness_sheet(self, ws, batch):
#         """Create dedicated sheet for data cleanliness breakdown."""
#         ws.title = "Data Cleanliness"
        
#         # Header styling
#         title_font = Font(size=14, bold=True, color="1F4E78")
#         header_fill = PatternFill(start_color="9B59B6", end_color="9B59B6", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
#         thin_border = Border(
#             left=Side(style='thin'),
#             right=Side(style='thin'),
#             top=Side(style='thin'),
#             bottom=Side(style='thin')
#         )
        
#         # Title
#         ws['A1'] = "Data Cleanliness Analysis"
#         ws['A1'].font = title_font
#         ws.merge_cells('A1:L1')
        
#         # Legend
#         ws['A3'] = "Filter Layers:"
#         ws['A3'].font = Font(bold=True)
#         ws['A4'] = "• Empty: Original empty cells (None/NaN)"
#         ws['A5'] = "• Negative: Values < 0 (always filtered)"
#         ws['A6'] = "• Above Threshold: Values > 1.2 × nominal wall thickness"
#         ws['A7'] = "• Below Min Real: Values < user-defined minimum"
        
#         # Headers
#         headers = [
#             'File', 'Cleanliness (%)', 
#             'Total Cells', 'Empty', 'Negative', 'Above Threshold', 'Below Min Real',
#             'Total Filtered', 'Valid Cells',
#             'Nominal (mm)', 'Min Real (mm)', 'Threshold (mm)'
#         ]
        
#         row = 9
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
#             cell.border = thin_border
        
#         # Data rows
#         row = 10
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=1).border = thin_border
            
#             stats = self._get_item_cleanliness(item, preset)
            
#             if stats:
#                 # Cleanliness percentage with color
#                 cleanliness_cell = ws.cell(row=row, column=2)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
#                 cleanliness_cell.alignment = Alignment(horizontal='center')
#                 cleanliness_cell.border = thin_border
                
#                 if stats.final_cleanliness_pct >= 90:
#                     cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="006100", bold=True)
#                 elif stats.final_cleanliness_pct >= 70:
#                     cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C5700", bold=True)
#                 elif stats.final_cleanliness_pct >= 50:
#                     cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C0006", bold=True)
#                 else:
#                     cleanliness_cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
#                     cleanliness_cell.font = Font(color="FFFFFF", bold=True)
                
#                 # Cell counts
#                 ws.cell(row=row, column=3).value = stats.total_cells
#                 ws.cell(row=row, column=4).value = stats.original_empty
#                 ws.cell(row=row, column=5).value = stats.negative_values
#                 ws.cell(row=row, column=6).value = stats.above_threshold
#                 ws.cell(row=row, column=7).value = stats.below_min_real
#                 ws.cell(row=row, column=8).value = stats.total_filtered
#                 ws.cell(row=row, column=9).value = stats.valid_cells
                
#                 # Parameters
#                 ws.cell(row=row, column=10).value = stats.nominal_mm
#                 ws.cell(row=row, column=11).value = stats.min_real_mm
#                 ws.cell(row=row, column=12).value = stats.upper_threshold_mm
                
#                 # Format and borders
#                 for col in range(3, 13):
#                     cell = ws.cell(row=row, column=col)
#                     cell.border = thin_border
#                     cell.alignment = Alignment(horizontal='right')
#                     if col >= 10 and cell.value is not None:
#                         cell.number_format = '0.000'
                
#                 # Highlight filtered counts if > 0
#                 for col in [4, 5, 6, 7]:  # Empty, Negative, Above, Below
#                     cell = ws.cell(row=row, column=col)
#                     if cell.value and cell.value > 0:
#                         cell.font = Font(color="9C5700")
                
#                 # Highlight valid cells in green
#                 valid_cell = ws.cell(row=row, column=9)
#                 valid_cell.font = Font(color="006100", bold=True)
#             else:
#                 # No cleanliness data available
#                 for col in range(2, 13):
#                     cell = ws.cell(row=row, column=col)
#                     cell.value = '-' if col == 2 else None
#                     cell.border = thin_border
#                     cell.alignment = Alignment(horizontal='center')
            
#             row += 1
        
#         # Auto-size columns
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['B'].width = 14
#         for col in range(3, 13):
#             ws.column_dimensions[get_column_letter(col)].width = 12
        
#         # Freeze header
#         ws.freeze_panes = 'A10'






# # app/services/export_service.py
# from pathlib import Path
# import json
# from datetime import datetime
# from openpyxl import Workbook
# from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
# from openpyxl.utils import get_column_letter

# from app.utils.cleanliness import calculate_cleanliness


# class ExportService:
#     def __init__(self, batch_service, datasets=None, cleanliness_cache=None):
#         self.batch_service = batch_service
#         self.datasets = datasets
#         self.cleanliness_cache = cleanliness_cache
    
#     def export_batch_to_excel(self, batch_id: str, output_path: Path = None) -> Path:
#         """Export batch results to Excel with formatting."""
#         batch = self.batch_service.get_batch_session(batch_id)
#         if not batch:
#             raise ValueError(f"Batch {batch_id} not found")
        
#         if not output_path:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch.get('name', 'batch'))
#             output_path = Path(f"{safe_name}_export_{timestamp}.xlsx")
        
#         wb = Workbook()
        
#         # Create sheets
#         self._create_summary_sheet(wb.active, batch)
#         self._create_results_sheet(wb.create_sheet("Detailed Results"), batch)
#         self._create_inputs_sheet(wb.create_sheet("Input Parameters"), batch)
#         self._create_cleanliness_sheet(wb.create_sheet("Data Cleanliness"), batch)
        
#         wb.save(output_path)
#         return output_path
    
#     def _get_item_cleanliness(self, item, preset):
#         """Get cleanliness for a single item, using cache if available."""
#         # Use cache if available (preferred)
#         if self.cleanliness_cache:
#             dataset_id = item.get('dataset_id')
#             if dataset_id:
#                 return self.cleanliness_cache.get_stats(dataset_id, preset)
        
#         # Fallback to direct calculation
#         if not self.datasets:
#             return None
        
#         try:
#             dataset = self.datasets.get(item['dataset_id'])
#             grid = dataset.df.iloc[:, 1:].values.tolist()
            
#             nominal_in = preset.get('nominal_wall_in')
#             nominal_mm = nominal_in * 25.4 if nominal_in else None
#             min_real_mm = preset.get('minimum_real_value_mm')
            
#             return calculate_cleanliness(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm)
#         except Exception as e:
#             print(f"Error calculating cleanliness for {item.get('filename', 'unknown')}: {e}")
#             return None
    
#     def _create_summary_sheet(self, ws, batch):
#         """Create summary overview sheet with key inputs and results."""
#         ws.title = "Summary"
        
#         # Header styling
#         title_font = Font(size=16, bold=True, color="1F4E78")
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Batch info section
#         ws['A1'] = "Batch Export Report"
#         ws['A1'].font = title_font
#         ws.merge_cells('A1:D1')
        
#         ws['A3'] = "Batch Information"
#         ws['A3'].font = Font(bold=True, size=12)
        
#         info_data = [
#             ('Batch Name:', batch.get('name', 'Unknown')),
#             ('Description:', batch.get('description', '')),
#             ('Created:', batch.get('created_at', '')[:19] if batch.get('created_at') else ''),
#             ('Total Files:', len(batch.get('items', []))),
#             ('Completed:', sum(1 for i in batch.get('items', []) if i.get('status') == 'complete')),
#             ('Errors:', sum(1 for i in batch.get('items', []) if i.get('status') == 'error')),
#             ('Pending:', sum(1 for i in batch.get('items', []) if i.get('status') == 'pending')),
#         ]
        
#         for idx, (label, value) in enumerate(info_data, start=4):
#             ws.cell(row=idx, column=1).value = label
#             ws.cell(row=idx, column=1).font = Font(bold=True)
#             ws.cell(row=idx, column=2).value = value
        
#         # Quick results summary table
#         row = len(info_data) + 6
#         ws.cell(row=row, column=1).value = "Results Summary"
#         ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
#         row += 1
        
#         # Extended headers with cleanliness
#         headers = [
#             'File', 'Status', 'Configuration',
#             'Cleanliness\n(%)', 'Valid\nCells',
#             'Corr Rate\n(mm/yr)', 'Min Real\n(mm)',
#             'Collapse RL', 'Burst RL', 
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',
#             'Min RL'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         # Data rows
#         items = batch.get('items', [])
#         for item in items:
#             if isinstance(item, str):
#                 continue
            
#             row += 1
#             ws.cell(row=row, column=1).value = item.get('filename', 'Unknown')
            
#             # Status with color
#             status_cell = ws.cell(row=row, column=2)
#             status = item.get('status', 'pending').upper()
#             status_cell.value = status
            
#             if status == 'COMPLETE':
#                 status_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                 status_cell.font = Font(color="006100")
#             elif status == 'ERROR':
#                 status_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                 status_cell.font = Font(color="9C0006")
#             elif status == 'PENDING':
#                 status_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                 status_cell.font = Font(color="9C5700")
            
#             # Configuration and inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
#             # Cleanliness data
#             stats = self._get_item_cleanliness(item, preset)
#             if stats:
#                 cleanliness_cell = ws.cell(row=row, column=4)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
#                 cleanliness_cell.alignment = Alignment(horizontal='center')
                
#                 # Color based on cleanliness level
#                 if stats.final_cleanliness_pct >= 90:
#                     cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="006100", bold=True)
#                 elif stats.final_cleanliness_pct >= 70:
#                     cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C5700", bold=True)
#                 else:
#                     cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C0006", bold=True)
                
#                 ws.cell(row=row, column=5).value = stats.valid_cells
#                 ws.cell(row=row, column=5).alignment = Alignment(horizontal='right')
            
#             # Input parameters
#             corr_rate_cell = ws.cell(row=row, column=6)
#             corr_rate_cell.value = preset.get('corrosion_rate_lml_mm_per_yr')
#             if corr_rate_cell.value is not None:
#                 corr_rate_cell.number_format = '0.000'
#                 corr_rate_cell.alignment = Alignment(horizontal='right')
            
#             min_real_cell = ws.cell(row=row, column=7)
#             min_real_cell.value = preset.get('minimum_real_value_mm')
#             if min_real_cell.value is not None:
#                 min_real_cell.number_format = '0.000'
#                 min_real_cell.alignment = Alignment(horizontal='right')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 ws.cell(row=row, column=8).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=9).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=10).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=11).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=12).value = summary.get('cf_bottom_sens_rl')
#                 ws.cell(row=row, column=13).value = summary.get('cf_top_sens_rl')
#                 ws.cell(row=row, column=14).value = summary.get('min_rl')
                
#                 # Format result numbers
#                 for col in range(8, 15):
#                     cell = ws.cell(row=row, column=col)
#                     if cell.value is not None:
#                         cell.number_format = '0.0'
#                         cell.alignment = Alignment(horizontal='right')
        
#         # Auto-size columns
#         for col in range(1, 15):
#             ws.column_dimensions[get_column_letter(col)].width = 13
        
#         # Specific widths
#         ws.column_dimensions['A'].width = 30  # Filename wider
#         ws.column_dimensions['C'].width = 25  # Configuration wider
#         ws.column_dimensions['D'].width = 12  # Cleanliness
#         ws.column_dimensions['E'].width = 10  # Valid Cells
#         ws.column_dimensions['F'].width = 11  # Corr Rate
#         ws.column_dimensions['G'].width = 11  # Min Real
        
#         # Freeze header row
#         ws.freeze_panes = f'B{len(info_data) + 8}'
    
#     def _create_results_sheet(self, ws, batch):
#         """Create detailed results sheet with all parameters."""
#         ws.title = "Detailed Results"
        
#         header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
#         thin_border = Border(
#             left=Side(style='thin'),
#             right=Side(style='thin'),
#             top=Side(style='thin'),
#             bottom=Side(style='thin')
#         )
        
#         # Comprehensive headers with cleanliness
#         headers = [
#             'File', 'Status', 'Configuration',
#             'Cleanliness (%)', 'Valid Cells',
#             'OD (in)', 'ID (in)', 'Thickness (in)',
#             'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service',
#             'Start Column', 's (mm)',
#             'Collapse RL', 'Burst RL',
#             'CF Bottom RL', 'CF Top RL',
#             'CF Bottom (S)', 'CF Top (S)',
#             'Min RL'
#         ]
        
#         # Write headers
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
#             cell.border = thin_border
        
#         # Write data
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=2).value = item.get('status', '').upper()
            
#             # Get preset inputs
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
#             # Cleanliness data
#             stats = self._get_item_cleanliness(item, preset)
#             if stats:
#                 cleanliness_cell = ws.cell(row=row, column=4)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
                
#                 ws.cell(row=row, column=5).value = stats.valid_cells
            
#             ws.cell(row=row, column=6).value = preset.get('external_diameter_in')
#             ws.cell(row=row, column=7).value = preset.get('internal_diameter_in')
#             ws.cell(row=row, column=8).value = preset.get('nominal_wall_in')
#             ws.cell(row=row, column=9).value = preset.get('corrosion_rate_lml_mm_per_yr')
#             ws.cell(row=row, column=10).value = preset.get('minimum_real_value_mm')
#             ws.cell(row=row, column=11).value = preset.get('years_service')
#             ws.cell(row=row, column=12).value = preset.get('start_column')
#             ws.cell(row=row, column=13).value = preset.get('s_mm')
            
#             # Results
#             if item.get('status') == 'complete' and item.get('results_summary'):
#                 summary = item['results_summary']
                
#                 if isinstance(summary, str):
#                     try:
#                         summary = json.loads(summary)
#                     except:
#                         continue
                
#                 ws.cell(row=row, column=14).value = summary.get('collapse_rl')
#                 ws.cell(row=row, column=15).value = summary.get('burst_rl')
#                 ws.cell(row=row, column=16).value = summary.get('cf_bottom_rl')
#                 ws.cell(row=row, column=17).value = summary.get('cf_top_rl')
#                 ws.cell(row=row, column=18).value = summary.get('cf_bottom_sens_rl')
#                 ws.cell(row=row, column=19).value = summary.get('cf_top_sens_rl')
#                 ws.cell(row=row, column=20).value = summary.get('min_rl')
            
#             # Apply borders and formatting
#             for col in range(1, len(headers) + 1):
#                 cell = ws.cell(row=row, column=col)
#                 cell.border = thin_border
                
#                 # Format numbers
#                 if col >= 4 and cell.value is not None:
#                     try:
#                         float(cell.value)
#                         if col == 4:  # Cleanliness
#                             cell.number_format = '0.0'
#                         elif col == 5:  # Valid cells
#                             cell.number_format = '0'
#                         elif col <= 13:  # Input params
#                             cell.number_format = '0.000'
#                         else:  # Results
#                             cell.number_format = '0.0'
#                         cell.alignment = Alignment(horizontal='right')
#                     except:
#                         pass
            
#             row += 1
        
#         # Auto-size columns
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 12
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['C'].width = 25
    
#     def _create_inputs_sheet(self, ws, batch):
#         """Create sheet showing all input parameters used."""
#         ws.title = "Input Parameters"
        
#         header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
        
#         # Comprehensive input parameters
#         headers = [
#             'File', 'Configuration',
#             'Pipe Type', 'Joint Type', 'Riser Model',
#             'External Dia (in)', 'Internal Dia (in)', 'Wall Thickness (in)',
#             'Corrosion Rate LML (mm/yr)', 'Years in Service',
#             'Min Real Value (mm)', 'Start Column', 's (mm)',
#             'Axial Tension (kips)', 'Bending My (ft-kips)',
#             'Collapse Pressure (psi)',
#             'Top Internal Pressure (psi)',
#             'VM Top Tension (kips)', 'VM Top Bending (ft-kips)',
#             'VM Bottom Tension (kips)', 'VM Bottom Bending (ft-kips)', 'VM Bottom Pressure (psi)',
#             'Run Burst', 'Run Collapse', 'Run CF Bottom', 'Run CF Top', 'Sensitivity Analysis'
#         ]
        
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=1, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
#         row = 2
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
            
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             col = 2
#             ws.cell(row=row, column=col).value = preset.get('config_display', 'Custom'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('pipe_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('joint_type', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('riser_model', ''); col += 1
#             ws.cell(row=row, column=col).value = preset.get('external_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('internal_diameter_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('nominal_wall_in'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('corrosion_rate_lml_mm_per_yr'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('years_service'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('minimum_real_value_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('start_column'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('s_mm'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('axial_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('bending_my_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('collapse_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('top_internal_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_top_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_tension_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_bending_ft_kips'); col += 1
#             ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_pressure_psi'); col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_burst', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_collapse', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_bottom', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_top', True) else 'No'; col += 1
#             ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_sensitivity', False) else 'No'; col += 1
            
#             row += 1
        
#         # Auto-size
#         for col in range(1, len(headers) + 1):
#             ws.column_dimensions[get_column_letter(col)].width = 15
        
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['B'].width = 25
    
#     def _create_cleanliness_sheet(self, ws, batch):
#         """Create dedicated sheet for data cleanliness breakdown."""
#         ws.title = "Data Cleanliness"
        
#         # Header styling
#         title_font = Font(size=14, bold=True, color="1F4E78")
#         header_fill = PatternFill(start_color="9B59B6", end_color="9B59B6", fill_type="solid")
#         header_font = Font(color="FFFFFF", bold=True)
#         thin_border = Border(
#             left=Side(style='thin'),
#             right=Side(style='thin'),
#             top=Side(style='thin'),
#             bottom=Side(style='thin')
#         )
        
#         # Title
#         ws['A1'] = "Data Cleanliness Analysis"
#         ws['A1'].font = title_font
#         ws.merge_cells('A1:L1')
        
#         # Legend
#         ws['A3'] = "Filter Layers:"
#         ws['A3'].font = Font(bold=True)
#         ws['A4'] = "• Empty: Original empty cells (None/NaN)"
#         ws['A5'] = "• Negative: Values < 0 (always filtered)"
#         ws['A6'] = "• Above Threshold: Values > 1.2 × nominal wall thickness"
#         ws['A7'] = "• Below Min Real: Values < user-defined minimum"
        
#         # Headers
#         headers = [
#             'File', 'Cleanliness (%)', 
#             'Total Cells', 'Empty', 'Negative', 'Above Threshold', 'Below Min Real',
#             'Total Filtered', 'Valid Cells',
#             'Nominal (mm)', 'Min Real (mm)', 'Threshold (mm)'
#         ]
        
#         row = 9
#         for col, header in enumerate(headers, 1):
#             cell = ws.cell(row=row, column=col)
#             cell.value = header
#             cell.fill = header_fill
#             cell.font = header_font
#             cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
#             cell.border = thin_border
        
#         # Data rows
#         row = 10
#         for item in batch.get('items', []):
#             if isinstance(item, str):
#                 continue
            
#             preset_name = item.get('preset_name', 'default')
#             preset = self.batch_service.get_preset(batch['id'], preset_name) or {}
            
#             ws.cell(row=row, column=1).value = item.get('filename', '')
#             ws.cell(row=row, column=1).border = thin_border
            
#             stats = self._get_item_cleanliness(item, preset)
            
#             if stats:
#                 # Cleanliness percentage with color
#                 cleanliness_cell = ws.cell(row=row, column=2)
#                 cleanliness_cell.value = stats.final_cleanliness_pct
#                 cleanliness_cell.number_format = '0.0'
#                 cleanliness_cell.alignment = Alignment(horizontal='center')
#                 cleanliness_cell.border = thin_border
                
#                 if stats.final_cleanliness_pct >= 90:
#                     cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="006100", bold=True)
#                 elif stats.final_cleanliness_pct >= 70:
#                     cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C5700", bold=True)
#                 elif stats.final_cleanliness_pct >= 50:
#                     cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
#                     cleanliness_cell.font = Font(color="9C0006", bold=True)
#                 else:
#                     cleanliness_cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
#                     cleanliness_cell.font = Font(color="FFFFFF", bold=True)
                
#                 # Cell counts
#                 ws.cell(row=row, column=3).value = stats.total_cells
#                 ws.cell(row=row, column=4).value = stats.original_empty
#                 ws.cell(row=row, column=5).value = stats.negative_values
#                 ws.cell(row=row, column=6).value = stats.above_threshold
#                 ws.cell(row=row, column=7).value = stats.below_min_real
#                 ws.cell(row=row, column=8).value = stats.total_filtered
#                 ws.cell(row=row, column=9).value = stats.valid_cells
                
#                 # Parameters
#                 ws.cell(row=row, column=10).value = stats.nominal_mm
#                 ws.cell(row=row, column=11).value = stats.min_real_mm
#                 ws.cell(row=row, column=12).value = stats.upper_threshold_mm
                
#                 # Format and borders
#                 for col in range(3, 13):
#                     cell = ws.cell(row=row, column=col)
#                     cell.border = thin_border
#                     cell.alignment = Alignment(horizontal='right')
#                     if col >= 10 and cell.value is not None:
#                         cell.number_format = '0.000'
                
#                 # Highlight filtered counts if > 0
#                 for col in [4, 5, 6, 7]:  # Empty, Negative, Above, Below
#                     cell = ws.cell(row=row, column=col)
#                     if cell.value and cell.value > 0:
#                         cell.font = Font(color="9C5700")
                
#                 # Highlight valid cells in green
#                 valid_cell = ws.cell(row=row, column=9)
#                 valid_cell.font = Font(color="006100", bold=True)
#             else:
#                 # No cleanliness data available
#                 for col in range(2, 13):
#                     cell = ws.cell(row=row, column=col)
#                     cell.value = '-' if col == 2 else None
#                     cell.border = thin_border
#                     cell.alignment = Alignment(horizontal='center')
            
#             row += 1
        
#         # Auto-size columns
#         ws.column_dimensions['A'].width = 30
#         ws.column_dimensions['B'].width = 14
#         for col in range(3, 13):
#             ws.column_dimensions[get_column_letter(col)].width = 12
        
#         # Freeze header
#         ws.freeze_panes = 'A10'









# app/services/export_service.py
from pathlib import Path
import json
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.utils.cleanliness import calculate_cleanliness
from app.services.window_stats import stats_from_inputs


class ExportService:
    def __init__(self, batch_service, datasets=None, cleanliness_cache=None):
        self.batch_service = batch_service
        self.datasets = datasets
        self.cleanliness_cache = cleanliness_cache
    
    def _get_item_inputs(self, item) -> dict:
        """Get inputs directly from item (new architecture: per-item inputs)."""
        item_inputs = item.get('inputs')
        if isinstance(item_inputs, str):
            try:
                return json.loads(item_inputs)
            except (json.JSONDecodeError, TypeError):
                return {}
        elif isinstance(item_inputs, dict):
            return item_inputs
        return {}
    
    def export_batch_to_excel(self, batch_id: str, output_path: Path = None) -> Path:
        """Export batch results to Excel with formatting."""
        batch = self.batch_service.get_batch_session(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")
        
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in batch.get('name', 'batch'))
            output_path = Path(f"{safe_name}_export_{timestamp}.xlsx")
        
        wb = Workbook()
        
        # Create sheets
        self._create_summary_sheet(wb.active, batch)
        self._create_results_sheet(wb.create_sheet("Detailed Results"), batch)
        self._create_inputs_sheet(wb.create_sheet("Input Parameters"), batch)
        self._create_cleanliness_sheet(wb.create_sheet("Data Cleanliness"), batch)

        # Computed once and shared by all three window sheets.
        window_data = self._collect_window_stats(batch)
        self._create_window_summary_sheet(wb.create_sheet("Window Summary"), window_data)
        self._create_window_matrix_sheet(wb.create_sheet("Window Mean (mm)"), window_data, 'mean')
        self._create_window_matrix_sheet(wb.create_sheet("Window Min (mm)"), window_data, 'min')

        wb.save(output_path)
        return output_path

    def _get_item_window_stats(self, item, preset):
        """Per-window statistics for a single item, or None if unavailable."""
        if not self.datasets:
            return None
        try:
            dataset = self.datasets.get(item['dataset_id'])
            grid = dataset.df.iloc[:, 1:].values.tolist()
            return stats_from_inputs(grid, preset)
        except Exception as e:
            print(f"Error computing window stats for {item.get('filename', 'unknown')}: {e}")
            return None

    # Positions are compared at this precision when lining files up.
    POSITION_DP = 3

    def _collect_window_stats(self, batch):
        """
        Window statistics for every item in the batch, computed once.

        Returns a list of (filename, FileWindowStats or None). All three window
        sheets share this, so a batch is only walked once however many sheets
        consume it.
        """
        collected = []
        for item in batch.get('items', []):
            if isinstance(item, str):
                continue
            filename = item.get('filename', '')
            preset = self._get_item_inputs(item)
            collected.append((filename, self._get_item_window_stats(item, preset)))
        return collected

    def _create_window_summary_sheet(self, ws, collected):
        """One row per file: the figures to read first."""
        ws.title = "Window Summary"

        title_font = Font(size=14, bold=True, color="1F4E78")
        header_fill = PatternFill(start_color="16A085", end_color="16A085", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        ws['A1'] = "Window Statistics - Summary"
        ws['A1'].font = title_font
        ws.merge_cells('A1:I1')

        ws['A3'] = "Notes:"
        ws['A3'].font = Font(bold=True)
        ws['A4'] = "• A window is an axial slice: Window Size points wide, advanced by Step Size, from Start Column"
        ws['A5'] = "• Mean and Min ignore empty cells and cells removed by the cleanliness filters"
        ws['A6'] = "• File Mean counts every valid cell once, so overlapping windows are not double-counted"
        ws['A7'] = "• Worst Window is the window with the lowest minimum - see the Window Min sheet for the profile"
        ws['A8'] = ("• File Mean and File Min cover the whole scan. Windows start after the Start Column offset "
                    "and stop at the last full window, so File Min can be lower than every window minimum.")
        ws['A8'].font = Font(italic=True, color="C0504D")

        headers = [
            'File', 'Windows', 'File Mean (mm)', 'File Min (mm)',
            'Worst Window #', 'Worst Window At (mm)', 'Worst Window Min (mm)',
            'Window Size (pts)', 'Step Size (pts)'
        ]
        header_row = 10
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border

        row = header_row + 1
        for filename, stats in collected:
            ws.cell(row=row, column=1).value = filename
            ws.cell(row=row, column=1).border = thin_border

            if not stats or not stats.windows:
                note = ws.cell(row=row, column=2)
                note.value = "No windows - check window size against grid length"
                note.font = Font(italic=True, color="999999")
                ws.merge_cells(start_row=row, start_column=2,
                               end_row=row, end_column=len(headers))
                row += 1
                continue

            scored = [w for w in stats.windows if w.min_mm is not None]
            worst = min(scored, key=lambda w: w.min_mm) if scored else None

            values = [
                stats.window_count,
                round(stats.file_mean_mm, 4) if stats.file_mean_mm is not None else None,
                round(stats.file_min_mm, 4) if stats.file_min_mm is not None else None,
                worst.window_num if worst else None,
                round(worst.position_mm, 2) if worst else None,
                round(worst.min_mm, 4) if worst else None,
                stats.window_points,
                stats.step_points,
            ]
            for offset, value in enumerate(values, 2):
                cell = ws.cell(row=row, column=offset)
                cell.value = value
                cell.border = thin_border
            row += 1

        if row > header_row + 1:
            ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(headers))}{row - 1}"
        ws.freeze_panes = ws.cell(row=header_row + 1, column=2)

        for col, width in enumerate([34, 10, 15, 14, 15, 20, 20, 16, 14], 1):
            ws.column_dimensions[get_column_letter(col)].width = width

    def _create_window_matrix_sheet(self, ws, collected, metric):
        """
        Windows down the side, files across the top.

        Rows are keyed on axial position, so a given row is the same physical
        place along the riser in every column. Scans that start at a different
        offset or end sooner simply leave gaps rather than being silently
        shifted into line, which is what keying on window number would do.

        metric is 'mean' or 'min'.
        """
        label = "Mean" if metric == 'mean' else "Min"
        ws.title = f"Window {label} (mm)"

        title_font = Font(size=14, bold=True, color="1F4E78")
        header_fill = PatternFill(start_color="16A085", end_color="16A085", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        usable = [(name, st) for name, st in collected if st and st.windows]

        ws['A1'] = f"Window {label} Wall Thickness (mm)"
        ws['A1'].font = title_font
        ws.merge_cells('A1:D1')
        ws['A3'] = f"Each row is one axial position. Each column is one file. Values are the {label.lower()} of that window."
        ws['A4'] = "A blank cell means that file has no window at that position."

        header_row = 6
        ws.cell(row=header_row, column=1).value = "Win #"
        ws.cell(row=header_row, column=2).value = "Position (mm)"
        for col, (name, _) in enumerate(usable, 3):
            ws.cell(row=header_row, column=col).value = name
        for col in range(1, len(usable) + 3):
            cell = ws.cell(row=header_row, column=col)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='bottom', wrap_text=True)
            cell.border = thin_border

        # position -> {column index: value}, plus the window numbers seen there
        rows: dict = {}
        numbers: dict = {}
        for col, (_, stats) in enumerate(usable, 3):
            for w in stats.windows:
                key = round(w.position_mm, self.POSITION_DP)
                value = w.mean_mm if metric == 'mean' else w.min_mm
                rows.setdefault(key, {})[col] = value
                numbers.setdefault(key, set()).add(w.window_num)

        row = header_row + 1
        for position in sorted(rows):
            # Only label the window number when every file agrees on it.
            seen = numbers[position]
            number_cell = ws.cell(row=row, column=1)
            number_cell.value = next(iter(seen)) if len(seen) == 1 else None
            number_cell.border = thin_border

            position_cell = ws.cell(row=row, column=2)
            position_cell.value = round(position, 2)
            position_cell.border = thin_border

            for col in range(3, len(usable) + 3):
                cell = ws.cell(row=row, column=col)
                value = rows[position].get(col)
                cell.value = round(value, 4) if value is not None else None
                cell.border = thin_border
            row += 1

        if not usable:
            ws.cell(row=header_row + 1, column=1).value = "No window statistics available for this batch"
            ws.cell(row=header_row + 1, column=1).font = Font(italic=True, color="999999")

        # Keep the position columns and the header visible while scrolling.
        ws.freeze_panes = ws.cell(row=header_row + 1, column=3)
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 14
        for col in range(3, len(usable) + 3):
            ws.column_dimensions[get_column_letter(col)].width = 16
    
    def _get_item_cleanliness(self, item, preset):
        """Get cleanliness for a single item, using cache if available."""
        # Use cache if available (preferred)
        if self.cleanliness_cache:
            dataset_id = item.get('dataset_id')
            if dataset_id:
                return self.cleanliness_cache.get_stats(dataset_id, preset)
        
        # Fallback to direct calculation
        if not self.datasets:
            return None
        
        try:
            dataset = self.datasets.get(item['dataset_id'])
            grid = dataset.df.iloc[:, 1:].values.tolist()
            
            nominal_in = preset.get('nominal_wall_in')
            nominal_mm = nominal_in * 25.4 if nominal_in else None
            min_real_mm = preset.get('minimum_real_value_mm')
            
            return calculate_cleanliness(grid, nominal_mm=nominal_mm, min_real_mm=min_real_mm)
        except Exception as e:
            print(f"Error calculating cleanliness for {item.get('filename', 'unknown')}: {e}")
            return None
    
    def _create_summary_sheet(self, ws, batch):
        """Create summary overview sheet with key inputs and results."""
        ws.title = "Summary"
        
        # Header styling
        title_font = Font(size=16, bold=True, color="1F4E78")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        
        # Batch info section
        ws['A1'] = "Batch Export Report"
        ws['A1'].font = title_font
        ws.merge_cells('A1:D1')
        
        ws['A3'] = "Batch Information"
        ws['A3'].font = Font(bold=True, size=12)
        
        info_data = [
            ('Batch Name:', batch.get('name', 'Unknown')),
            ('Description:', batch.get('description', '')),
            ('Created:', batch.get('created_at', '')[:19] if batch.get('created_at') else ''),
            ('Total Files:', len(batch.get('items', []))),
            ('Completed:', sum(1 for i in batch.get('items', []) if i.get('status') == 'complete')),
            ('Errors:', sum(1 for i in batch.get('items', []) if i.get('status') == 'error')),
            ('Pending:', sum(1 for i in batch.get('items', []) if i.get('status') == 'pending')),
        ]
        
        for idx, (label, value) in enumerate(info_data, start=4):
            ws.cell(row=idx, column=1).value = label
            ws.cell(row=idx, column=1).font = Font(bold=True)
            ws.cell(row=idx, column=2).value = value
        
        # Quick results summary table
        row = len(info_data) + 6
        ws.cell(row=row, column=1).value = "Results Summary"
        ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
        row += 1
        
        # Extended headers with cleanliness
        headers = [
            'File', 'Status', 'Configuration',
            'Cleanliness\n(%)', 'Valid\nCells',
            'Corr Rate\n(mm/yr)', 'Min Real\n(mm)',
            'Collapse RL', 'Burst RL', 
            'CF Bottom RL', 'CF Top RL',
            'CF Bottom (S)', 'CF Top (S)',
            'Min RL'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Data rows
        items = batch.get('items', [])
        for item in items:
            if isinstance(item, str):
                continue
            
            row += 1
            ws.cell(row=row, column=1).value = item.get('filename', 'Unknown')
            
            # Status with color
            status_cell = ws.cell(row=row, column=2)
            status = item.get('status', 'pending').upper()
            status_cell.value = status
            
            if status == 'COMPLETE':
                status_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                status_cell.font = Font(color="006100")
            elif status == 'ERROR':
                status_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                status_cell.font = Font(color="9C0006")
            elif status == 'PENDING':
                status_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
                status_cell.font = Font(color="9C5700")
            
            # Get inputs directly from item (new architecture)
            preset = self._get_item_inputs(item)
            
            ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
            # Cleanliness data
            stats = self._get_item_cleanliness(item, preset)
            if stats:
                cleanliness_cell = ws.cell(row=row, column=4)
                cleanliness_cell.value = stats.final_cleanliness_pct
                cleanliness_cell.number_format = '0.0'
                cleanliness_cell.alignment = Alignment(horizontal='center')
                
                # Color based on cleanliness level
                if stats.final_cleanliness_pct >= 90:
                    cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                    cleanliness_cell.font = Font(color="006100", bold=True)
                elif stats.final_cleanliness_pct >= 70:
                    cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
                    cleanliness_cell.font = Font(color="9C5700", bold=True)
                else:
                    cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                    cleanliness_cell.font = Font(color="9C0006", bold=True)
                
                ws.cell(row=row, column=5).value = stats.valid_cells
                ws.cell(row=row, column=5).alignment = Alignment(horizontal='right')
            
            # Input parameters
            corr_rate_cell = ws.cell(row=row, column=6)
            corr_rate_cell.value = preset.get('corrosion_rate_lml_mm_per_yr')
            if corr_rate_cell.value is not None:
                corr_rate_cell.number_format = '0.000'
                corr_rate_cell.alignment = Alignment(horizontal='right')
            
            min_real_cell = ws.cell(row=row, column=7)
            min_real_cell.value = preset.get('minimum_real_value_mm')
            if min_real_cell.value is not None:
                min_real_cell.number_format = '0.000'
                min_real_cell.alignment = Alignment(horizontal='right')
            
            # Results
            if item.get('status') == 'complete' and item.get('results_summary'):
                summary = item['results_summary']
                
                if isinstance(summary, str):
                    try:
                        summary = json.loads(summary)
                    except:
                        continue
                
                ws.cell(row=row, column=8).value = summary.get('collapse_rl')
                ws.cell(row=row, column=9).value = summary.get('burst_rl')
                ws.cell(row=row, column=10).value = summary.get('cf_bottom_rl')
                ws.cell(row=row, column=11).value = summary.get('cf_top_rl')
                ws.cell(row=row, column=12).value = summary.get('cf_bottom_sens_rl')
                ws.cell(row=row, column=13).value = summary.get('cf_top_sens_rl')
                ws.cell(row=row, column=14).value = summary.get('min_rl')
                
                # Format result numbers
                for col in range(8, 15):
                    cell = ws.cell(row=row, column=col)
                    if cell.value is not None:
                        cell.number_format = '0.0'
                        cell.alignment = Alignment(horizontal='right')
        
        # Auto-size columns
        for col in range(1, 15):
            ws.column_dimensions[get_column_letter(col)].width = 13
        
        # Specific widths
        ws.column_dimensions['A'].width = 30  # Filename wider
        ws.column_dimensions['C'].width = 25  # Configuration wider
        ws.column_dimensions['D'].width = 12  # Cleanliness
        ws.column_dimensions['E'].width = 10  # Valid Cells
        ws.column_dimensions['F'].width = 11  # Corr Rate
        ws.column_dimensions['G'].width = 11  # Min Real
        
        # Freeze header row
        ws.freeze_panes = f'B{len(info_data) + 8}'
    
    def _create_results_sheet(self, ws, batch):
        """Create detailed results sheet with all parameters."""
        ws.title = "Detailed Results"
        
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Comprehensive headers with cleanliness
        headers = [
            'File', 'Status', 'Configuration',
            'Cleanliness (%)', 'Valid Cells',
            'OD (in)', 'ID (in)', 'Thickness (in)',
            'Corr Rate (mm/yr)', 'Min Real (mm)', 'Years Service',
            'Start Column', 's (mm)',
            'Collapse RL', 'Burst RL',
            'CF Bottom RL', 'CF Top RL',
            'CF Bottom (S)', 'CF Top (S)',
            'Min RL'
        ]
        
        # Write headers
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border
        
        # Write data
        row = 2
        for item in batch.get('items', []):
            if isinstance(item, str):
                continue
            
            ws.cell(row=row, column=1).value = item.get('filename', '')
            ws.cell(row=row, column=2).value = item.get('status', '').upper()
            
            # Get inputs directly from item (new architecture)
            preset = self._get_item_inputs(item)
            
            ws.cell(row=row, column=3).value = preset.get('config_display', 'Custom')
            
            # Cleanliness data
            stats = self._get_item_cleanliness(item, preset)
            if stats:
                cleanliness_cell = ws.cell(row=row, column=4)
                cleanliness_cell.value = stats.final_cleanliness_pct
                cleanliness_cell.number_format = '0.0'
                
                ws.cell(row=row, column=5).value = stats.valid_cells
            
            ws.cell(row=row, column=6).value = preset.get('external_diameter_in')
            ws.cell(row=row, column=7).value = preset.get('internal_diameter_in')
            ws.cell(row=row, column=8).value = preset.get('nominal_wall_in')
            ws.cell(row=row, column=9).value = preset.get('corrosion_rate_lml_mm_per_yr')
            ws.cell(row=row, column=10).value = preset.get('minimum_real_value_mm')
            ws.cell(row=row, column=11).value = preset.get('years_service')
            ws.cell(row=row, column=12).value = preset.get('start_column')
            ws.cell(row=row, column=13).value = preset.get('s_mm')
            
            # Results
            if item.get('status') == 'complete' and item.get('results_summary'):
                summary = item['results_summary']
                
                if isinstance(summary, str):
                    try:
                        summary = json.loads(summary)
                    except:
                        continue
                
                ws.cell(row=row, column=14).value = summary.get('collapse_rl')
                ws.cell(row=row, column=15).value = summary.get('burst_rl')
                ws.cell(row=row, column=16).value = summary.get('cf_bottom_rl')
                ws.cell(row=row, column=17).value = summary.get('cf_top_rl')
                ws.cell(row=row, column=18).value = summary.get('cf_bottom_sens_rl')
                ws.cell(row=row, column=19).value = summary.get('cf_top_sens_rl')
                ws.cell(row=row, column=20).value = summary.get('min_rl')
            
            # Apply borders and formatting
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=col)
                cell.border = thin_border
                
                # Format numbers
                if col >= 4 and cell.value is not None:
                    try:
                        float(cell.value)
                        if col == 4:  # Cleanliness
                            cell.number_format = '0.0'
                        elif col == 5:  # Valid cells
                            cell.number_format = '0'
                        elif col <= 13:  # Input params
                            cell.number_format = '0.000'
                        else:  # Results
                            cell.number_format = '0.0'
                        cell.alignment = Alignment(horizontal='right')
                    except:
                        pass
            
            row += 1
        
        # Auto-size columns
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 12
        
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['C'].width = 25
    
    def _create_inputs_sheet(self, ws, batch):
        """Create sheet showing all input parameters used."""
        ws.title = "Input Parameters"
        
        header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        
        # Comprehensive input parameters
        headers = [
            'File', 'Configuration',
            'Pipe Type', 'Joint Type', 'Riser Model',
            'External Dia (in)', 'Internal Dia (in)', 'Wall Thickness (in)',
            'Corrosion Rate LML (mm/yr)', 'Years in Service',
            'Min Real Value (mm)', 'Start Column', 's (mm)',
            'Axial Tension (kips)', 'Bending My (ft-kips)',
            'Collapse Pressure (psi)',
            'Top Internal Pressure (psi)',
            'VM Top Tension (kips)', 'VM Top Bending (ft-kips)',
            'VM Bottom Tension (kips)', 'VM Bottom Bending (ft-kips)', 'VM Bottom Pressure (psi)',
            'Run Burst', 'Run Collapse', 'Run CF Bottom', 'Run CF Top', 'Sensitivity Analysis'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        row = 2
        for item in batch.get('items', []):
            if isinstance(item, str):
                continue
            
            ws.cell(row=row, column=1).value = item.get('filename', '')
            
            # Get inputs directly from item (new architecture)
            preset = self._get_item_inputs(item)
            
            col = 2
            ws.cell(row=row, column=col).value = preset.get('config_display', 'Custom'); col += 1
            ws.cell(row=row, column=col).value = preset.get('pipe_type', ''); col += 1
            ws.cell(row=row, column=col).value = preset.get('joint_type', ''); col += 1
            ws.cell(row=row, column=col).value = preset.get('riser_model', ''); col += 1
            ws.cell(row=row, column=col).value = preset.get('external_diameter_in'); col += 1
            ws.cell(row=row, column=col).value = preset.get('internal_diameter_in'); col += 1
            ws.cell(row=row, column=col).value = preset.get('nominal_wall_in'); col += 1
            ws.cell(row=row, column=col).value = preset.get('corrosion_rate_lml_mm_per_yr'); col += 1
            ws.cell(row=row, column=col).value = preset.get('years_service'); col += 1
            ws.cell(row=row, column=col).value = preset.get('minimum_real_value_mm'); col += 1
            ws.cell(row=row, column=col).value = preset.get('start_column'); col += 1
            ws.cell(row=row, column=col).value = preset.get('s_mm'); col += 1
            ws.cell(row=row, column=col).value = preset.get('axial_tension_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('bending_my_ft_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('collapse_pressure_psi'); col += 1
            ws.cell(row=row, column=col).value = preset.get('top_internal_pressure_psi'); col += 1
            ws.cell(row=row, column=col).value = preset.get('von_mises_top_tension_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('von_mises_top_bending_ft_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_tension_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_bending_ft_kips'); col += 1
            ws.cell(row=row, column=col).value = preset.get('von_mises_bottom_pressure_psi'); col += 1
            ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_burst', True) else 'No'; col += 1
            ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_collapse', True) else 'No'; col += 1
            ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_bottom', True) else 'No'; col += 1
            ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_top', True) else 'No'; col += 1
            ws.cell(row=row, column=col).value = 'Yes' if preset.get('run_cf_sensitivity', False) else 'No'; col += 1
            
            row += 1
        
        # Auto-size
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 15
        
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 25
    
    def _create_cleanliness_sheet(self, ws, batch):
        """Create dedicated sheet for data cleanliness breakdown."""
        ws.title = "Data Cleanliness"
        
        # Header styling
        title_font = Font(size=14, bold=True, color="1F4E78")
        header_fill = PatternFill(start_color="9B59B6", end_color="9B59B6", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Title
        ws['A1'] = "Data Cleanliness Analysis"
        ws['A1'].font = title_font
        ws.merge_cells('A1:L1')
        
        # Legend
        ws['A3'] = "Filter Layers:"
        ws['A3'].font = Font(bold=True)
        ws['A4'] = "• Empty: Original empty cells (None/NaN)"
        ws['A5'] = "• Negative: Values < 0 (always filtered)"
        ws['A6'] = "• Above Threshold: Values > 1.2 × nominal wall thickness"
        ws['A7'] = "• Below Min Real: Values < user-defined minimum"
        
        # Headers
        headers = [
            'File', 'Cleanliness (%)', 
            'Total Cells', 'Empty', 'Negative', 'Above Threshold', 'Below Min Real',
            'Total Filtered', 'Valid Cells',
            'Nominal (mm)', 'Min Real (mm)', 'Threshold (mm)'
        ]
        
        row = 9
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border
        
        # Data rows
        row = 10
        for item in batch.get('items', []):
            if isinstance(item, str):
                continue
            
            # Get inputs directly from item (new architecture)
            preset = self._get_item_inputs(item)
            
            ws.cell(row=row, column=1).value = item.get('filename', '')
            ws.cell(row=row, column=1).border = thin_border
            
            stats = self._get_item_cleanliness(item, preset)
            
            if stats:
                # Cleanliness percentage with color
                cleanliness_cell = ws.cell(row=row, column=2)
                cleanliness_cell.value = stats.final_cleanliness_pct
                cleanliness_cell.number_format = '0.0'
                cleanliness_cell.alignment = Alignment(horizontal='center')
                cleanliness_cell.border = thin_border
                
                if stats.final_cleanliness_pct >= 90:
                    cleanliness_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                    cleanliness_cell.font = Font(color="006100", bold=True)
                elif stats.final_cleanliness_pct >= 70:
                    cleanliness_cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
                    cleanliness_cell.font = Font(color="9C5700", bold=True)
                elif stats.final_cleanliness_pct >= 50:
                    cleanliness_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                    cleanliness_cell.font = Font(color="9C0006", bold=True)
                else:
                    cleanliness_cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
                    cleanliness_cell.font = Font(color="FFFFFF", bold=True)
                
                # Cell counts
                ws.cell(row=row, column=3).value = stats.total_cells
                ws.cell(row=row, column=4).value = stats.original_empty
                ws.cell(row=row, column=5).value = stats.negative_values
                ws.cell(row=row, column=6).value = stats.above_threshold
                ws.cell(row=row, column=7).value = stats.below_min_real
                ws.cell(row=row, column=8).value = stats.total_filtered
                ws.cell(row=row, column=9).value = stats.valid_cells
                
                # Parameters
                ws.cell(row=row, column=10).value = stats.nominal_mm
                ws.cell(row=row, column=11).value = stats.min_real_mm
                ws.cell(row=row, column=12).value = stats.upper_threshold_mm
                
                # Format and borders
                for col in range(3, 13):
                    cell = ws.cell(row=row, column=col)
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal='right')
                    if col >= 10 and cell.value is not None:
                        cell.number_format = '0.000'
                
                # Highlight filtered counts if > 0
                for col in [4, 5, 6, 7]:  # Empty, Negative, Above, Below
                    cell = ws.cell(row=row, column=col)
                    if cell.value and cell.value > 0:
                        cell.font = Font(color="9C5700")
                
                # Highlight valid cells in green
                valid_cell = ws.cell(row=row, column=9)
                valid_cell.font = Font(color="006100", bold=True)
            else:
                # No cleanliness data available
                for col in range(2, 13):
                    cell = ws.cell(row=row, column=col)
                    cell.value = '-' if col == 2 else None
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal='center')
            
            row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 14
        for col in range(3, 13):
            ws.column_dimensions[get_column_letter(col)].width = 12
        
        # Freeze header
        ws.freeze_panes = 'A10'