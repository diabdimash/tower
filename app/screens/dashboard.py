# # screens/dashboard.py
# from nicegui import ui
# from ..screens import screen
# from datetime import datetime

# @screen('/')
# def dashboard_screen(ctx):
#     # Header at top level
#     with ui.header().classes('bg-gradient-to-r from-blue-600 to-blue-700 shadow-lg'):
#         with ui.row().classes('w-full items-center justify-between px-6'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.icon('security').classes('text-3xl text-white')
#                 ui.label('Integrity Analysis Platform').classes('text-2xl font-bold text-white')
            
#             with ui.row().classes('gap-2'):
#                 ui.button('Sessions', 
#                     on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')  # Use your existing session_selector
#                 ).props('flat').classes('text-white')
#                 ui.button('Settings', icon='settings').props('flat round').classes('text-white')
    
#     # Main content
#     with ui.column().classes('w-full min-h-screen bg-gradient-to-br from-gray-50 to-gray-100'):
#         with ui.element('div').classes('w-full max-w-7xl mx-auto p-8'):
#             # Section: Corrosion
#             with ui.element('div').classes('mb-8'):
#                 ui.label('Corrosion Analysis').classes('text-2xl font-bold text-gray-800 mb-4')
                
#                 with ui.row().classes('gap-4'):
#                     # LML Analysis Card
#                     with ui.card().classes('flex-1 hover:shadow-xl transition-all cursor-pointer'):
#                         with ui.column().classes('p-6'):
#                             with ui.row().classes('items-center gap-3 mb-3'):
#                                 ui.icon('grid_on').classes('text-4xl text-blue-500')
#                                 ui.label('LML Analysis').classes('text-xl font-bold')
                            
#                             ui.label('Local Metal Loss analysis with wall thickness grid data').classes('text-gray-600 mb-4')
                            
#                             with ui.row().classes('gap-2'):
#                                 # Single File - Create new session
#                                 def start_single_analysis():
#                                     session_id = ctx.session_service.create_session(
#                                         session_type='single',
#                                         name=f'Analysis {datetime.now().strftime("%Y-%m-%d %H:%M")}'
#                                     )
#                                     ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                                
#                                 ui.button(
#                                     'New Analysis',
#                                     on_click=start_single_analysis,
#                                     icon='add'
#                                 ).classes('bg-blue-500 text-white')

#                                 # View Sessions
#                                 ui.button(
#                                     'View Sessions', 
#                                     on_click=lambda: ui.navigate.to('/corrosion/lml/sessions'),
#                                     icon='folder_open'
#                                 ).props('outline')
                                
#                                 # Batch Processing
#                                 ui.button(
#                                     'Batch Processing',
#                                     on_click=lambda: ui.navigate.to('/corrosion/lml/batch'),  # Direct navigation, no session ID
#                                     icon='layers'
#                                 ).props('outline')
                                
#                             # Quick stats
#                             with ui.row().classes('mt-4 pt-4 border-t gap-4 text-sm'):
#                                 # Get actual counts using get_recent
#                                 try:
#                                     single_sessions = ctx.session_service.get_recent(limit=100, session_type='single')
#                                     batch_sessions = ctx.session_service.get_recent(limit=100, session_type='batch')
                                    
#                                     single_count = len(single_sessions) if single_sessions else 0
#                                     batch_count = len(batch_sessions) if batch_sessions else 0
                                    
#                                     ui.label(f'{single_count} analyses').classes('text-gray-500')
#                                     ui.label(f'{batch_count} batch sessions').classes('text-gray-500')
#                                 except Exception:
#                                     ui.label('Sessions available').classes('text-gray-500')
                    
#                     # Future corrosion analyses placeholder
#                     with ui.card().classes('flex-1 opacity-50'):
#                         with ui.column().classes('p-6'):
#                             with ui.row().classes('items-center gap-3 mb-3'):
#                                 ui.icon('water_damage').classes('text-4xl text-gray-400')
#                                 ui.label('Other Corrosion').classes('text-xl font-bold')
#                             ui.label('Additional corrosion analysis methods').classes('text-gray-600')
#                             ui.button('Coming Soon').props('disabled').classes('mt-4')
            
#             # Section: Fracture Mechanics
#             with ui.element('div').classes('mb-8'):
#                 ui.label('Fracture Mechanics').classes('text-2xl font-bold text-gray-800 mb-4')
                
#                 with ui.row().classes('gap-4'):
#                     with ui.card().classes('flex-1 opacity-50'):
#                         with ui.column().classes('p-6'):
#                             with ui.row().classes('items-center gap-3 mb-3'):
#                                 ui.icon('broken_image').classes('text-4xl text-gray-400')
#                                 ui.label('Crack Growth Analysis').classes('text-xl font-bold')
#                             ui.label('Fatigue and fracture mechanics calculations').classes('text-gray-600')
#                             ui.button('Coming Soon').props('disabled').classes('mt-4')






# # screens/dashboard.py
# from nicegui import ui
# from ..screens import screen
# from datetime import datetime

# @screen('/')
# def dashboard_screen(ctx):
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .hero-gradient {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#     }
#     .card-hover {
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid transparent;
#     }
#     .card-hover:hover {
#         transform: translateY(-4px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.1);
#     }
#     .feature-card {
#         background: white;
#         border-radius: 12px;
#         overflow: hidden;
#     }
#     .stat-badge {
#         background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
#         padding: 4px 12px;
#         border-radius: 20px;
#         font-size: 0.875rem;
#     }
#     .quick-action {
#         transition: all 0.2s;
#     }
#     .quick-action:hover {
#         background: rgba(99, 102, 241, 0.05);
#         transform: scale(1.02);
#     }
#     </style>
#     ''')
    
#     # Minimal header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('w-full max-w-7xl mx-auto px-6 items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 # Logo/Brand
#                 with ui.element('div').classes('flex items-center gap-2'):
#                     ui.icon('analytics').classes('text-2xl text-indigo-600')
#                     ui.label('Tower').classes('text-xl font-bold text-gray-900')
#                     ui.label('Analysis Platform').classes('text-sm text-gray-500')
            
#             # Minimal navigation
#             with ui.row().classes('gap-1'):
#                 ui.button(icon='folder_open', on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat round')
#                 ui.button(icon='batch_prediction', on_click=lambda: ui.navigate.to('/corrosion/lml/batch')).props('flat round')
#                 ui.button(icon='settings').props('flat round')
                
#     # Main content with hero section
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         # Hero Section
#         with ui.element('div').classes('hero-gradient w-full py-16'):
#             with ui.column().classes('max-w-7xl mx-auto px-6 text-white'):
#                 ui.label('Welcome back').classes('text-lg opacity-90')
#                 ui.label('Pipeline Integrity Analysis').classes('text-4xl font-bold mb-2')
                
#                 # Quick stats row
#                 with ui.row().classes('gap-8 mt-8'):
#                     # Get stats
#                     try:
#                         sessions = ctx.session_service.get_recent(limit=100)
#                         active_count = len([s for s in sessions if s.get('current_results')])
                        
#                         stats = [
#                             ('Total Analyses', len(sessions), 'trending_up'),
#                             ('Completed', active_count, 'check_circle'),
#                             ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule'),
#                         ]
#                     except:
#                         stats = [
#                             ('Total Analyses', 0, 'trending_up'),
#                             ('Completed', 0, 'check_circle'),
#                             ('This Week', 0, 'schedule'),
#                         ]
                    
#                     for label, count, icon in stats:
#                         with ui.column().classes('items-center'):
#                             ui.icon(icon).classes('text-3xl mb-1 opacity-80')
#                             ui.label(str(count)).classes('text-2xl font-bold')
#                             ui.label(label).classes('text-sm opacity-80')
        
#         # Main content area
#         with ui.element('div').classes('max-w-7xl mx-auto px-6 py-8 -mt-8'):
#             # Quick Actions Bar
#             with ui.card().classes('feature-card mb-8 p-4'):
#                 with ui.row().classes('items-center justify-between'):
#                     ui.label('Quick Actions').classes('text-lg font-semibold text-gray-800')
                    
#                     with ui.row().classes('gap-2'):
#                         # New Analysis button - primary action
#                         def start_analysis():
#                             session_id = ctx.session_service.create_session(
#                                 session_type='single',
#                                 name=f'Analysis {datetime.now().strftime("%H:%M")}'
#                             )
#                             ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
                        
#                         ui.button('New Analysis', icon='add_circle', on_click=start_analysis).props('unelevated').classes('bg-indigo-600')
                        
#                         # Quick access buttons
#                         ui.button('Recent', icon='history', on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat')
#                         ui.button('Batch', icon='layers', on_click=lambda: ui.navigate.to('/corrosion/lml/batch')).props('flat')
            
#             # Analysis Types Grid
#             ui.label('Analysis Methods').classes('text-xl font-bold text-gray-800 mb-4')
            
#             with ui.row().classes('gap-4 mb-8'):
#                 # LML Analysis - Primary Card
#                 with ui.card().classes('feature-card card-hover flex-1 cursor-pointer').on('click', start_analysis):
#                     # Colored top accent
#                     ui.element('div').classes('h-2 bg-gradient-to-r from-indigo-500 to-purple-600')
                    
#                     with ui.column().classes('p-6'):
#                         with ui.row().classes('items-start justify-between mb-4'):
#                             with ui.column():
#                                 ui.label('LML Analysis').classes('text-xl font-bold text-gray-900')
#                                 ui.label('Local Metal Loss').classes('text-sm text-indigo-600 font-medium')
#                             ui.icon('grid_on').classes('text-3xl text-indigo-600')
                        
#                         ui.label(
#                             'Comprehensive wall thickness grid analysis for corrosion assessment and remaining life calculations.'
#                         ).classes('text-gray-600 mb-4 leading-relaxed')
                        
#                         # Features list
#                         with ui.column().classes('gap-2 mb-4'):
#                             for feature in ['Wall thickness grids', 'Remaining life calculation', 'Pressure analysis']:
#                                 with ui.row().classes('items-center gap-2'):
#                                     ui.icon('check').classes('text-green-500 text-sm')
#                                     ui.label(feature).classes('text-sm text-gray-700')
                        
#                         # Action row
#                         with ui.row().classes('items-center justify-between pt-4 border-t'):
#                             with ui.row().classes('gap-4 text-sm'):
#                                 recent_sessions = ctx.session_service.get_recent(limit=5)
#                                 if recent_sessions:
#                                     ui.label(f'{len(recent_sessions)} recent').classes('text-gray-500')
                            
#                             ui.icon('arrow_forward').classes('text-indigo-600')
                
#                 # Batch Processing Card
#                 with ui.card().classes('feature-card card-hover flex-1 cursor-pointer').on(
#                     'click', lambda: ui.navigate.to('/corrosion/lml/batch')
#                 ):
#                     ui.element('div').classes('h-2 bg-gradient-to-r from-green-500 to-teal-600')
                    
#                     with ui.column().classes('p-6'):
#                         with ui.row().classes('items-start justify-between mb-4'):
#                             with ui.column():
#                                 ui.label('Batch Processing').classes('text-xl font-bold text-gray-900')
#                                 ui.label('Multiple Files').classes('text-sm text-green-600 font-medium')
#                             ui.icon('batch_prediction').classes('text-3xl text-green-600')
                        
#                         ui.label(
#                             'Process multiple inspection files simultaneously with preset configurations and parallel execution.'
#                         ).classes('text-gray-600 mb-4 leading-relaxed')
                        
#                         with ui.column().classes('gap-2 mb-4'):
#                             for feature in ['Parallel processing', 'Preset management', 'Bulk export']:
#                                 with ui.row().classes('items-center gap-2'):
#                                     ui.icon('check').classes('text-green-500 text-sm')
#                                     ui.label(feature).classes('text-sm text-gray-700')
                        
#                         with ui.row().classes('items-center justify-between pt-4 border-t'):
#                             batch_sessions = ctx.batch_service.list_batch_sessions(limit=5)
#                             if batch_sessions:
#                                 total_files = sum(s.get('total_files', 0) for s in batch_sessions)
#                                 ui.label(f'{total_files} files processed').classes('text-sm text-gray-500')
#                             else:
#                                 ui.label('Ready to process').classes('text-sm text-gray-500')
                            
#                             ui.icon('arrow_forward').classes('text-green-600')
            
#             # Recent Activity Section
#             ui.label('Recent Activity').classes('text-xl font-bold text-gray-800 mb-4')
            
#             with ui.card().classes('feature-card p-4'):
#                 recent = ctx.session_service.get_recent(limit=5)
                
#                 if recent:
#                     with ui.column().classes('gap-2'):
#                         for session in recent:
#                             with ui.row().classes('items-center justify-between p-3 hover:bg-gray-50 rounded-lg quick-action cursor-pointer').on(
#                                 'click', lambda s=session: ui.navigate.to(f'/corrosion/lml/session/{s["id"]}/calc')
#                             ):
#                                 with ui.row().classes('items-center gap-3'):
#                                     # Status icon
#                                     if session.get('current_results'):
#                                         ui.icon('check_circle').classes('text-green-500')
#                                     else:
#                                         ui.icon('pending').classes('text-gray-400')
                                    
#                                     with ui.column().classes('gap-0'):
#                                         ui.label(session['name']).classes('font-medium text-gray-900')
#                                         created = datetime.fromisoformat(session['created_at'])
#                                         ui.label(created.strftime('%b %d, %H:%M')).classes('text-xs text-gray-500')
                                
#                                 ui.icon('chevron_right').classes('text-gray-400')
                    
#                     # View all link
#                     ui.separator()
#                     with ui.row().classes('justify-center pt-2'):
#                         ui.button('View All Sessions', icon='arrow_forward').props('flat').on(
#                             'click', lambda: ui.navigate.to('/corrosion/lml/sessions')
#                         ).classes('text-indigo-600')
#                 else:
#                     with ui.column().classes('items-center py-8'):
#                         ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
#                         ui.label('No recent activity').classes('text-gray-500')
#                         ui.button('Start First Analysis', on_click=start_analysis).props('flat').classes('text-indigo-600 mt-2')

# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False















































# # screens/dashboard.py
# from nicegui import ui
# from ..screens import screen
# from datetime import datetime

# @screen('/')
# def dashboard_screen(ctx):
#     # Custom styles
#     ui.add_head_html('''
#     <style>
#     .hero-gradient {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         border-radius: 16px;
#     }
#     .card-hover {
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid transparent;
#     }
#     .card-hover:hover {
#         transform: translateY(-4px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.1);
#     }
#     .feature-card {
#         background: white;
#         border-radius: 12px;
#         overflow: hidden;
#         height: 100%;
#         display: flex;
#         flex-direction: column;
#     }
#     .card-content {
#         flex-grow: 1;
#         display: flex;
#         flex-direction: column;
#     }
#     .card-row {
#         display: grid;
#         grid-template-columns: repeat(3, 1fr);
#         gap: 1.5rem;
#     }
#     @media (max-width: 1280px) {
#         .card-row {
#             grid-template-columns: repeat(2, 1fr);
#         }
#     }
#     @media (max-width: 768px) {
#         .card-row {
#             grid-template-columns: 1fr;
#         }
#     }
#     .coming-soon {
#         opacity: 0.6;
#         cursor: not-allowed;
#     }
#     .coming-soon:hover {
#         transform: none !important;
#     }
#     .quick-action:hover {
#         background: rgba(99, 102, 241, 0.05);
#     }
#     .content-container {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     </style>
#     ''')
    
#     # Define analysis methods by category
#     ANALYSIS_CATEGORIES = {
#         'Corrosion Analysis': [
#             {
#                 'id': 'lml',
#                 'name': 'LML Analysis',
#                 'subtitle': 'Local Metal Loss',
#                 'description': 'Comprehensive wall thickness grid analysis for corrosion assessment and remaining life calculations.',
#                 'icon': 'grid_on',
#                 'color': 'from-indigo-500 to-purple-600',
#                 'icon_color': 'text-indigo-600',
#                 'features': ['Wall thickness grids', 'Remaining life calculation', '4 Loads'],
#                 'enabled': True,
#                 'action': lambda: start_single_analysis(ctx)
#             },
#             {
#                 'id': 'batch',
#                 'name': 'Batch Processing',
#                 'subtitle': 'Multiple Files',
#                 'description': 'Process multiple inspection files simultaneously with preset configurations and parallel execution.',
#                 'icon': 'batch_prediction',
#                 'color': 'from-green-500 to-teal-600',
#                 'icon_color': 'text-green-600',
#                 'features': ['Parallel processing', 'Preset management', 'Bulk export'],
#                 'enabled': True,
#                 'action': lambda: ui.navigate.to('/corrosion/lml/batch')
#             },
#             {
#                 'id': 'general',
#                 'name': 'General Corrosion',
#                 'subtitle': 'B31G/RSTRENG',
#                 'description': 'Industry standard assessments for general corrosion defects using established methodologies.',
#                 'icon': 'water_damage',
#                 'color': 'from-blue-500 to-cyan-600',
#                 'icon_color': 'text-blue-600',
#                 'features': ['?', '?', 'DNV-RP-F101'],
#                 'enabled': False
#             }
#         ],
#         'Fracture Mechanics': [
#             {
#                 'id': 'fatigue_single',
#                 'name': 'Fatigue Analysis',
#                 'subtitle': 'Single Joint',
#                 'description': 'BS7910 crack growth analysis for individual joints with FAD assessment and Paris law calculations.',
#                 'icon': 'timeline',
#                 'color': 'from-orange-500 to-red-600',
#                 'icon_color': 'text-orange-600',
#                 'features': ['BS7910:2015', 'Paris law', 'FAD diagram'],
#                 'enabled': True,  # <- ENABLED
#                 'action': lambda: ui.navigate.to('/fatigue')
#             },
#             {
#                 'id': 'fatigue_batch',
#                 'name': 'Fatigue Batch',
#                 'subtitle': 'Multiple Joints',
#                 'description': 'Process multiple joints from Excel input with parallel execution and comprehensive reporting.',
#                 'icon': 'batch_prediction',
#                 'color': 'from-red-500 to-pink-600',
#                 'icon_color': 'text-red-600',
#                 'features': ['Excel import', 'Parallel processing', 'Batch export'],
#                 'enabled': True,  # <- ENABLED (or False until Part 6 is done)
#                 'action': lambda: ui.navigate.to('/fatigue/batch')
#             },
#             {
#                 'id': 'sif',
#                 'name': 'SIF Analysis',
#                 'subtitle': 'Stress Intensity',
#                 'description': 'Stress intensity factor calculations for various crack geometries and loading conditions.',
#                 'icon': 'show_chart',
#                 'color': 'from-purple-500 to-pink-600',
#                 'icon_color': 'text-purple-600',
#                 'features': ['Mode I/II/III', 'Combined loading', 'API 579'],
#                 'enabled': False
#             }
#         ],
#         'Dent Assessment': [
#             {
#                 'id': 'plain',
#                 'name': 'Plain Dents',
#                 'subtitle': 'Geometric',
#                 'description': 'Assessment of plain dents without metal loss using strain-based criteria.',
#                 'icon': 'compress',
#                 'color': 'from-teal-500 to-green-600',
#                 'icon_color': 'text-teal-600',
#                 'features': ['Depth assessment', 'Strain calculation', 'API 579'],
#                 'enabled': False
#             },
#             {
#                 'id': 'combined',
#                 'name': 'Combined Defects',
#                 'subtitle': 'Dent + Metal Loss',
#                 'description': 'Complex assessment for dents with associated corrosion or gouging.',
#                 'icon': 'layers',
#                 'color': 'from-yellow-500 to-orange-600',
#                 'icon_color': 'text-yellow-600',
#                 'features': ['Interaction rules', 'FEA validation', 'Repair criteria'],
#                 'enabled': False
#             }
#         ]
#     }
    
#     def start_single_analysis(ctx):
#         session_id = ctx.session_service.create_session(
#             session_type='single',
#             name=f'Analysis {datetime.now().strftime("%H:%M")}'
#         )
#         ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
    
#     def start_fatigue_single(ctx):
#         """Start a new fatigue analysis session."""
#         # Create fatigue session using fatigue service
#         session_id = ctx.fatigue_engine.service.create_session(
#             name=f'Fatigue {datetime.now().strftime("%H:%M")}'
#         )
#         ui.navigate.to(f'/fatigue/session/{session_id}')

#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('content-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 with ui.element('div').classes('flex items-center gap-2'):
#                     ui.icon('analytics').classes('text-2xl text-indigo-600')
#                     ui.label('Tower').classes('text-xl font-bold text-gray-900')
#                     ui.label('Analysis Platform').classes('text-sm text-gray-500')
            
#             # with ui.row().classes('gap-1'):
#             #     ui.button(icon='folder_open', on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat round').tooltip('Sessions')
#             #     ui.button(icon='batch_prediction', on_click=lambda: ui.navigate.to('/corrosion/lml/batch')).props('flat round').tooltip('Batch')
#             #     ui.button(icon='settings').props('flat round').tooltip('Settings')
#             with ui.row().classes('gap-1'):
#                 ui.button(icon='folder_open', on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat round').tooltip('Corrosion Sessions')
#                 ui.button(icon='batch_prediction', on_click=lambda: ui.navigate.to('/corrosion/lml/batch')).props('flat round').tooltip('Corrosion Batch')
#                 ui.button(icon='timeline', on_click=lambda: ui.navigate.to('/fatigue')).props('flat round').tooltip('Fatigue Analysis')
#                 ui.button(icon='settings').props('flat round').tooltip('Settings')
    
#     # Main content
#     with ui.column().classes('w-full min-h-screen bg-gray-50'):
#         with ui.element('div').classes('content-container w-full py-8'):
            
#             # # Hero section - now with rounded edges and contained width
#             # with ui.element('div').classes('hero-gradient w-full py-12 px-8 mb-8 shadow-xl'):
#             #     with ui.column().classes('text-white'):
#             #         ui.label('Welcome back').classes('text-lg opacity-90')
#             #         ui.label('Pipeline Integrity Analysis').classes('text-4xl font-bold mb-2')
                    
#             #         # Stats row
#             #         with ui.row().classes('gap-8 mt-8'):
#             #             try:
#             #                 sessions = ctx.session_service.get_recent(limit=100)
#             #                 active_count = len([s for s in sessions if s.get('current_results')])
#             #                 stats = [
#             #                     ('Total Analyses', len(sessions), 'trending_up'),
#             #                     ('Completed', active_count, 'check_circle'),
#             #                     ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule'),
#             #                 ]
#             #             except:
#             #                 stats = [
#             #                     ('Total Analyses', 0, 'trending_up'),
#             #                     ('Completed', 0, 'check_circle'),
#             #                     ('This Week', 0, 'schedule'),
#             #                 ]
                        
#             #             for label, count, icon in stats:
#             #                 with ui.column().classes('items-center'):
#             #                     ui.icon(icon).classes('text-3xl mb-1 opacity-80')
#             #                     ui.label(str(count)).classes('text-2xl font-bold')
#             #                     ui.label(label).classes('text-sm opacity-80')
#             # Hero section
#             with ui.element('div').classes('hero-gradient w-full py-12 px-8 mb-8 shadow-xl'):
#                 with ui.column().classes('text-white'):
#                     ui.label('Welcome back').classes('text-lg opacity-90')
#                     ui.label('Pipeline Integrity Analysis').classes('text-4xl font-bold mb-2')
                    
#                     # Stats row
#                     with ui.row().classes('gap-8 mt-8'):
#                         try:
#                             sessions = ctx.session_service.get_recent(limit=100)
#                             active_count = len([s for s in sessions if s.get('current_results')])
                            
#                             # Also count fatigue sessions
#                             try:
#                                 fatigue_sessions = ctx.fatigue_engine.service.list_sessions()
#                                 fatigue_count = len(fatigue_sessions)
#                             except:
#                                 fatigue_count = 0
                            
#                             stats = [
#                                 ('Corrosion Analyses', len(sessions), 'grid_on'),
#                                 ('Fatigue Analyses', fatigue_count, 'timeline'),
#                                 ('Completed', active_count, 'check_circle'),
#                             ]
#                         except:
#                             stats = [
#                                 ('Corrosion Analyses', 0, 'grid_on'),
#                                 ('Fatigue Analyses', 0, 'timeline'),
#                                 ('Completed', 0, 'check_circle'),
#                             ]
                        
#                         for label, count, icon in stats:
#                             with ui.column().classes('items-center'):
#                                 ui.icon(icon).classes('text-3xl mb-1 opacity-80')
#                                 ui.label(str(count)).classes('text-2xl font-bold')
#                                 ui.label(label).classes('text-sm opacity-80')
            
#             # # Quick Actions Bar
#             # with ui.card().classes('feature-card mb-8 p-4'):
#             #     with ui.row().classes('items-center justify-between'):
#             #         ui.label('Quick Actions').classes('text-lg font-semibold text-gray-800')
                    
#             #         with ui.row().classes('gap-2'):
#             #             ui.button('New Analysis', icon='add_circle', 
#             #                      on_click=lambda: start_single_analysis(ctx)).props('unelevated').classes('bg-indigo-600')
#             #             ui.button('Recent', icon='history', 
#             #                      on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat')
#             #             ui.button('Batch', icon='layers', 
#             #                      on_click=lambda: ui.navigate.to('/corrosion/lml/batch')).props('flat')
#             # Quick Actions Bar
#             with ui.card().classes('feature-card mb-8 p-4'):
#                 with ui.row().classes('items-center justify-between'):
#                     ui.label('Quick Actions').classes('text-lg font-semibold text-gray-800')
                    
#                     with ui.row().classes('gap-2'):
#                         # Corrosion actions
#                         ui.button('New Corrosion', icon='grid_on', 
#                                  on_click=lambda: start_single_analysis(ctx)).props('unelevated').classes('bg-indigo-600')
                        
#                         # Fatigue actions
#                         ui.button('New Fatigue', icon='timeline',
#                                  on_click=lambda: ui.navigate.to('/fatigue')).props('unelevated').classes('bg-orange-600')
                        
#                         ui.button('Recent', icon='history', 
#                                  on_click=lambda: ui.navigate.to('/corrosion/lml/sessions')).props('flat')
            
#             # # Analysis Methods with Tabs
#             # ui.label('Analysis Methods').classes('text-xl font-bold text-gray-800 mb-4')
            
#             # with ui.tabs().classes('w-full') as tabs:
#             #     tab_refs = {}
#             #     for category in ANALYSIS_CATEGORIES.keys():
#             #         tab_refs[category] = ui.tab(category)
            
#             # with ui.tab_panels(tabs, value=tab_refs['Corrosion Analysis']).classes('w-full bg-transparent').style('background: transparent; box-shadow: none;'):
#             #     for category, methods in ANALYSIS_CATEGORIES.items():
#             #         with ui.tab_panel(tab_refs[category]).classes('p-0'):  # Remove default padding
#             #             # Cards start at same alignment as other sections
#             #             with ui.element('div').classes('card-row pt-4'):
#             #                 for method in methods:
#             #                     create_method_card(method, ctx)
            
#             # # Recent Activity
#             # with ui.element('div').classes('mt-8'):
#             #     create_recent_activity_section(ctx)

#             # Analysis Methods with Tabs
#             ui.label('Analysis Methods').classes('text-xl font-bold text-gray-800 mb-4')
            
#             with ui.tabs().classes('w-full') as tabs:
#                 tab_refs = {}
#                 for category in ANALYSIS_CATEGORIES.keys():
#                     tab_refs[category] = ui.tab(category)
            
#             with ui.tab_panels(tabs, value=tab_refs['Corrosion Analysis']).classes('w-full bg-transparent').style('background: transparent; box-shadow: none;'):
#                 for category, methods in ANALYSIS_CATEGORIES.items():
#                     with ui.tab_panel(tab_refs[category]).classes('p-0'):
#                         with ui.element('div').classes('card-row pt-4'):
#                             for method in methods:
#                                 create_method_card(method, ctx)
            
#             # Recent Activity
#             with ui.element('div').classes('mt-8'):
#                 create_recent_activity_section(ctx)

# def create_method_card(method, ctx):
#     """Create method card with original beautiful design."""
#     card_classes = 'feature-card card-hover cursor-pointer'
#     if not method['enabled']:
#         card_classes = 'feature-card coming-soon'
    
#     card = ui.element('div').classes(card_classes)
    
#     if method['enabled'] and method.get('action'):
#         card.on('click', method['action'])
    
#     with card:
#         with ui.element('div').classes('feature-card'):
#             # Colored top accent
#             ui.element('div').classes(f'h-2 bg-gradient-to-r {method["color"]}')
            
#             with ui.column().classes('p-6 card-content'):
#                 with ui.row().classes('items-start justify-between mb-4'):
#                     with ui.column():
#                         ui.label(method['name']).classes('text-xl font-bold text-gray-900')
#                         ui.label(method['subtitle']).classes(f'text-sm {method["icon_color"]} font-medium')
#                     ui.icon(method['icon']).classes(f'text-3xl {method["icon_color"]}')
                
#                 ui.label(method['description']).classes('text-gray-600 mb-4 leading-relaxed flex-grow')
                
#                 # Features list
#                 with ui.column().classes('gap-2 mb-4'):
#                     for feature in method['features']:
#                         with ui.row().classes('items-center gap-2'):
#                             icon_color = 'text-green-500' if method['enabled'] else 'text-gray-400'
#                             ui.icon('check').classes(f'{icon_color} text-sm')
#                             ui.label(feature).classes('text-sm text-gray-700')
                
#                 # Action row
#                 with ui.row().classes('items-center justify-between pt-4 border-t mt-auto'):
#                     if method['enabled']:
#                         ui.label('Available').classes('text-sm text-green-600')
#                         ui.icon('arrow_forward').classes(method['icon_color'])
#                     else:
#                         ui.label('Coming Soon').classes('text-sm text-gray-500')
#                         ui.icon('lock').classes('text-gray-400')

# # def create_recent_activity_section(ctx):
# #     """Create recent activity section."""
# #     ui.label('Recent Activity').classes('text-xl font-bold text-gray-800 mb-4')
    
# #     with ui.card().classes('feature-card p-4'):
# #         recent = ctx.session_service.get_recent(limit=5)
        
# #         if recent:
# #             with ui.column().classes('gap-2'):
# #                 for session in recent:
# #                     with ui.row().classes('items-center justify-between p-3 hover:bg-gray-50 rounded-lg quick-action cursor-pointer').on(
# #                         'click', lambda s=session: ui.navigate.to(f'/corrosion/lml/session/{s["id"]}/calc')
# #                     ):
# #                         with ui.row().classes('items-center gap-3'):
# #                             if session.get('current_results'):
# #                                 ui.icon('check_circle').classes('text-green-500')
# #                             else:
# #                                 ui.icon('pending').classes('text-gray-400')
                            
# #                             with ui.column().classes('gap-0'):
# #                                 ui.label(session['name']).classes('font-medium text-gray-900')
# #                                 created = datetime.fromisoformat(session['created_at'])
# #                                 ui.label(created.strftime('%b %d, %H:%M')).classes('text-xs text-gray-500')
                        
# #                         ui.icon('chevron_right').classes('text-gray-400')
            
# #             ui.separator()
# #             with ui.row().classes('justify-center pt-2'):
# #                 ui.button('View All Sessions', icon='arrow_forward').props('flat').on(
# #                     'click', lambda: ui.navigate.to('/corrosion/lml/sessions')
# #                 ).classes('text-indigo-600')
# #         else:
# #             with ui.column().classes('items-center py-8'):
# #                 ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
# #                 ui.label('No recent activity').classes('text-gray-500')

# # def _is_this_week(session):
# #     """Check if session was created this week."""
# #     try:
# #         created = datetime.fromisoformat(session['created_at'])
# #         now = datetime.now()
# #         week_start = now - datetime.timedelta(days=now.weekday())
# #         return created >= week_start
# #     except:
# #         return False


# def create_recent_activity_section(ctx):
#     """Create recent activity section with both corrosion and fatigue."""
#     ui.label('Recent Activity').classes('text-xl font-bold text-gray-800 mb-4')
    
#     with ui.card().classes('feature-card p-4'):
#         # Tabs for different analysis types
#         with ui.tabs().classes('w-full') as activity_tabs:
#             corrosion_tab = ui.tab('Corrosion', icon='grid_on')
#             fatigue_tab = ui.tab('Fatigue', icon='timeline')
        
#         with ui.tab_panels(activity_tabs, value=corrosion_tab).classes('w-full'):
#             # Corrosion recent
#             with ui.tab_panel(corrosion_tab):
#                 _build_corrosion_activity(ctx)
            
#             # Fatigue recent
#             with ui.tab_panel(fatigue_tab):
#                 _build_fatigue_activity(ctx)


# def _build_corrosion_activity(ctx):
#     """Build corrosion recent activity list."""
#     recent = ctx.session_service.get_recent(limit=5)
    
#     if recent:
#         with ui.column().classes('gap-2'):
#             for session in recent:
#                 with ui.row().classes('items-center justify-between p-3 hover:bg-gray-50 rounded-lg quick-action cursor-pointer').on(
#                     'click', lambda s=session: ui.navigate.to(f'/corrosion/lml/session/{s["id"]}/calc')
#                 ):
#                     with ui.row().classes('items-center gap-3'):
#                         if session.get('current_results'):
#                             ui.icon('check_circle').classes('text-green-500')
#                         else:
#                             ui.icon('pending').classes('text-gray-400')
                        
#                         with ui.column().classes('gap-0'):
#                             ui.label(session['name']).classes('font-medium text-gray-900')
#                             created = datetime.fromisoformat(session['created_at'])
#                             ui.label(created.strftime('%b %d, %H:%M')).classes('text-xs text-gray-500')
                    
#                     ui.icon('chevron_right').classes('text-gray-400')
        
#         ui.separator()
#         with ui.row().classes('justify-center pt-2'):
#             ui.button('View All Sessions', icon='arrow_forward').props('flat').on(
#                 'click', lambda: ui.navigate.to('/corrosion/lml/sessions')
#             ).classes('text-indigo-600')
#     else:
#         with ui.column().classes('items-center py-8'):
#             ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
#             ui.label('No recent corrosion analyses').classes('text-gray-500')


# def _build_fatigue_activity(ctx):
#     """Build fatigue recent activity list."""
#     try:
#         recent = ctx.fatigue_engine.service.list_sessions()[:5]
#     except:
#         recent = []
    
#     if recent:
#         with ui.column().classes('gap-2'):
#             for session in recent:
#                 completed = session.get('completed_joints', 0)
#                 total = session.get('total_joints', 0)
                
#                 with ui.row().classes('items-center justify-between p-3 hover:bg-gray-50 rounded-lg quick-action cursor-pointer').on(
#                     'click', lambda s=session: ui.navigate.to(f'/fatigue/session/{s["id"]}')
#                 ):
#                     with ui.row().classes('items-center gap-3'):
#                         if completed == total and total > 0:
#                             ui.icon('check_circle').classes('text-green-500')
#                         elif completed > 0:
#                             ui.icon('pending').classes('text-orange-400')
#                         else:
#                             ui.icon('schedule').classes('text-gray-400')
                        
#                         with ui.column().classes('gap-0'):
#                             ui.label(session['name']).classes('font-medium text-gray-900')
#                             with ui.row().classes('gap-2'):
#                                 if total > 0:
#                                     ui.label(f'{completed}/{total} joints').classes('text-xs text-gray-500')
#                                 created = datetime.fromisoformat(session['created_at'])
#                                 ui.label(created.strftime('%b %d, %H:%M')).classes('text-xs text-gray-500')
                    
#                     ui.icon('chevron_right').classes('text-gray-400')
        
#         ui.separator()
#         with ui.row().classes('justify-center pt-2'):
#             ui.button('View All Fatigue Sessions', icon='arrow_forward').props('flat').on(
#                 'click', lambda: ui.navigate.to('/fatigue/batch')
#             ).classes('text-orange-600')
#     else:
#         with ui.column().classes('items-center py-8'):
#             ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
#             ui.label('No recent fatigue analyses').classes('text-gray-500')
#             ui.button('Start Fatigue Analysis', icon='add', 
#                      on_click=lambda: ui.navigate.to('/fatigue')).props('flat').classes('text-orange-600 mt-2')


# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False








































# # screens/dashboard.py
# from nicegui import ui
# from ..screens import screen
# from datetime import datetime

# @screen('/')
# def dashboard_screen(ctx):
#     # Custom styles
#     ui.add_head_html('''
#     <style>

#     /* Reset body margins and set full background */
#     body, html {
#         margin: 0;
#         padding: 0;
#         background: #f8fafc;
#     }

#     /* NiceGUI container reset */
#     .nicegui-content {
#         padding: 0 !important;
#         margin: 0 !important;
#         background: #f8fafc;
#     }

#     /* Main page background */
#     .q-page {
#         background: #f8fafc !important;
#         padding: 0 !important;
#     }

#     /* Full page wrapper */
#     .dashboard-page {
#         background: #f8fafc;
#         min-height: 100vh;
#         width: 100%;
#     }

#     /* Content container */
#     .content-container {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }

#     /* Main content area */
#     .main-content {
#         padding: 2rem 1.5rem;
#         max-width: 1400px;
#         margin: 0 auto;
#     }
#     .app-header {
#         background: white;
#         border-bottom: 1px solid #e2e8f0;
#         position: sticky;
#         top: 0;
#         z-index: 100;
#     }

#     .header-inner {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#         height: 60px;
#         display: flex;
#         align-items: center;
#         justify-content: space-between;
#     }

#     .header-logo {
#         display: flex;
#         align-items: center;
#         gap: 12px;
#     }

#     .header-logo-icon {
#         width: 36px;
#         height: 36px;
#         background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
#         border-radius: 10px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         color: white;
#     }

#     .header-logo-text {
#         font-size: 1.125rem;
#         font-weight: 700;
#         color: #0f172a;
#     }

#     .header-logo-subtitle {
#         font-size: 0.75rem;
#         color: #64748b;
#         margin-left: 8px;
#         padding-left: 8px;
#         border-left: 1px solid #e2e8f0;
#     }

#     .header-nav {
#         display: flex;
#         align-items: center;
#         gap: 2px;
#     }

#     .header-nav-btn {
#         display: flex;
#         align-items: center;
#         gap: 6px;
#         padding: 8px 14px;
#         font-size: 0.8125rem;
#         font-weight: 500;
#         color: #64748b;
#         background: transparent;
#         border: none;
#         border-radius: 8px;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .header-nav-btn:hover {
#         background: #f1f5f9;
#         color: #0f172a;
#     }

#     .header-nav-btn.active {
#         background: #f1f5f9;
#         color: #0f172a;
#     }

#     .header-divider {
#         width: 1px;
#         height: 24px;
#         background: #e2e8f0;
#         margin: 0 8px;
#     }

#     .header-actions {
#         display: flex;
#         align-items: center;
#         gap: 2px;
#     }

#     .header-icon-btn {
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         width: 36px;
#         height: 36px;
#         color: #64748b;
#         background: transparent;
#         border: none;
#         border-radius: 8px;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .header-icon-btn:hover {
#         background: #f1f5f9;
#         color: #0f172a;
#     }

#     .header-version {
#         font-size: 0.625rem;
#         font-weight: 600;
#         color: #94a3b8;
#         background: #f1f5f9;
#         padding: 4px 8px;
#         border-radius: 4px;
#         margin-left: 4px;
#     }

#     .hero-gradient {
#         background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
#         border-radius: 16px;
#         position: relative;
#         overflow: hidden;
#     }

#     .hero-gradient::before {
#         content: '';
#         position: absolute;
#         top: -50%;
#         right: -20%;
#         width: 400px;
#         height: 400px;
#         background: radial-gradient(circle, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
#         border-radius: 50%;
#     }

#     .hero-status {
#         position: absolute;
#         top: 1.25rem;
#         right: 1.25rem;
#         display: flex;
#         align-items: center;
#         gap: 6px;
#         padding: 6px 12px;
#         background: rgba(34, 197, 94, 0.15);
#         border-radius: 20px;
#         z-index: 10;
#     }

#     .hero-status-dot {
#         width: 6px;
#         height: 6px;
#         background: #4ade80;
#         border-radius: 50%;
#         animation: pulse-dot 2s ease-in-out infinite;
#     }

#     @keyframes pulse-dot {
#         0%, 100% { opacity: 1; }
#         50% { opacity: 0.5; }
#     }

#     .hero-status-text {
#         font-size: 0.625rem;
#         font-weight: 600;
#         color: #4ade80;
#         text-transform: uppercase;
#         letter-spacing: 0.05em;
#     }

#     .hero-content {
#         position: relative;
#         z-index: 10;
#     }

#     .hero-greeting {
#         font-size: 1.2rem;
#         color: rgba(255,255,255,0.6);
#         margin-bottom: 0.25rem;
#     }

#     .hero-title {
#         font-size: 1.7rem;
#         font-weight: 700;
#         color: white;
#         margin-bottom: 1.5rem;
#     }

#     .hero-stats {
#         display: flex;
#         gap: 1rem;
#         flex-wrap: wrap;
#     }

#     .hero-stat {
#         background: rgba(255, 255, 255, 0.08);
#         border: 1px solid rgba(255, 255, 255, 0.1);
#         border-radius: 12px;
#         padding: 1rem 1.25rem;
#         min-width: 140px;
#     }

#     .hero-stat-header {
#         display: flex;
#         align-items: center;
#         gap: 8px;
#         margin-bottom: 0.5rem;
#     }

#     .hero-stat-icon {
#         width: 28px;
#         height: 28px;
#         background: rgba(255,255,255,0.1);
#         border-radius: 6px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         color: rgba(255,255,255,0.7);
#     }

#     .hero-stat-label {
#         font-size: 0.6875rem;
#         color: rgba(255,255,255,0.5);
#         text-transform: uppercase;
#         letter-spacing: 0.03em;
#     }

#     .hero-stat-value {
#         font-size: 1.5rem;
#         font-weight: 700;
#         color: white;
#         line-height: 1;
#     }

#     .hero-stat-sub {
#         font-size: 0.6875rem;
#         color: #4ade80;
#         margin-top: 0.375rem;
#         display: flex;
#         align-items: center;
#         gap: 4px;
#     }

#     .hero-stat-sub.neutral {
#         color: rgba(255,255,255,0.5);
#     }

#     .hero-divider {
#         width: 1px;
#         background: rgba(255,255,255,0.1);
#         align-self: stretch;
#         margin: 0 0.5rem;
#     }

#     .hero-insight {
#         margin-top: 1.25rem;
#         padding-top: 1rem;
#         border-top: 1px solid rgba(255,255,255,0.1);
#         display: flex;
#         align-items: center;
#         gap: 0.75rem;
#     }

#     .hero-insight-icon {
#         width: 32px;
#         height: 32px;
#         background: rgba(251, 191, 36, 0.15);
#         border-radius: 8px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         color: #fbbf24;
#     }

#     .hero-insight-text {
#         font-size: 0.8125rem;
#         color: rgba(255,255,255,0.7);
#     }

#     .hero-insight-link {
#         font-size: 0.75rem;
#         font-weight: 600;
#         color: #818cf8;
#         margin-left: auto;
#         cursor: pointer;
#         transition: color 0.15s;
#     }

#     .hero-insight-link:hover {
#         color: #a5b4fc;
#     }


#     .card-hover {
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid transparent;
#     }
#     .card-hover:hover {
#         transform: translateY(-4px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.1);
#     }
#     .feature-card {
#         background: white;
#         border-radius: 12px;
#         overflow: hidden;
#         height: 100%;
#         display: flex;
#         flex-direction: column;
#     }
#     .card-content {
#         flex-grow: 1;
#         display: flex;
#         flex-direction: column;
#     }
#     .card-row {
#         display: grid;
#         grid-template-columns: repeat(3, 1fr);
#         gap: 1.5rem;
#     }
#     @media (max-width: 1280px) {
#         .card-row {
#             grid-template-columns: repeat(2, 1fr);
#         }
#     }
#     @media (max-width: 768px) {
#         .card-row {
#             grid-template-columns: 1fr;
#         }
#     }
#     .coming-soon {
#         opacity: 0.6;
#         cursor: not-allowed;
#     }
#     .coming-soon:hover {
#         transform: none !important;
#     }
#     .quick-action:hover {
#         background: rgba(99, 102, 241, 0.05);
#     }
#     .content-container {
#         max-width: 1400px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     .activity-item {
#         transition: all 0.15s ease;
#     }
#     .activity-item:hover {
#         background-color: #f8fafc;
#     }

#     .quick-actions-bar {
#         background: white;
#         border: 1px solid #e2e8f0;
#         border-radius: 12px;
#         padding: 1rem 1.5rem;
#         display: flex;
#         align-items: center;
#         gap: 1rem;
#         box-shadow: 0 1px 3px rgba(0,0,0,0.04);
#     }

#     .qa-label {
#         font-size: 0.9375rem;
#         font-weight: 600;
#         color: #1e293b;
#     }

#     .qa-divider {
#         width: 1px;
#         height: 24px;
#         background: #e2e8f0;
#     }

#     .qa-buttons {
#         display: flex;
#         align-items: center;
#         gap: 0.5rem;
#     }

#     .qa-btn {
#         display: inline-flex;
#         align-items: center;
#         justify-content: center;
#         gap: 6px;
#         padding: 8px 20px;
#         min-width: 120px;
#         border-radius: 8px;
#         font-size: 0.8125rem;
#         font-weight: 500;
#         cursor: pointer;
#         transition: all 0.15s ease;
#         border: 1px solid transparent;
#         background: #f1f5f9;
#         color: #475569;
#     }

#     .qa-btn:hover {
#         background: #e2e8f0;
#         color: #1e293b;
#     }

#     .qa-btn.primary {
#         background: #1e293b;
#         color: white;
#         border-color: #1e293b;
#     }

#     .qa-btn.primary:hover {
#         background: #0f172a;
#     }

#     .hero-status {
#         position: absolute;
#         top: 1.5rem;
#         right: 1.5rem;
#         display: flex;
#         align-items: center;
#         gap: 6px;
#         padding: 6px 12px;
#         background: rgba(34, 197, 94, 0.15);
#         border-radius: 20px;
#         z-index: 10;
#     }

#     .hero-status-dot {
#         width: 6px;
#         height: 6px;
#         background: #4ade80;
#         border-radius: 50%;
#         animation: pulse-dot 2s ease-in-out infinite;
#     }

#     @keyframes pulse-dot {
#         0%, 100% { opacity: 1; }
#         50% { opacity: 0.5; }
#     }

#     .hero-status-text {
#         font-size: 0.6875rem;
#         font-weight: 500;
#         color: #4ade80;
#         text-transform: uppercase;
#         letter-spacing: 0.03em;
#     }

#     .section-header {
#         display: flex;
#         align-items: center;
#         justify-content: space-between;
#         margin-bottom: 1rem;
#     }

#     .section-title {
#         font-size: 1.125rem;
#         font-weight: 700;
#         color: #0f172a;
#     }

#     .methods-grid {
#         display: grid;
#         grid-template-columns: repeat(3, 1fr);
#         gap: 1rem;
#     }

#     @media (max-width: 1024px) {
#         .methods-grid { grid-template-columns: repeat(2, 1fr); }
#     }

#     @media (max-width: 640px) {
#         .methods-grid { grid-template-columns: 1fr; }
#     }

#     .method-card {
#         background: white;
#         border: 1px solid #e2e8f0;
#         border-radius: 12px;
#         padding: 1.25rem;
#         cursor: pointer;
#         transition: all 0.2s ease;
#         display: flex;
#         flex-direction: column;
#         height: 100%;
#     }

#     .method-card:hover {
#         border-color: #cbd5e1;
#         box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
#         transform: translateY(-2px);
#     }

#     .method-card.disabled {
#         opacity: 0.6;
#         cursor: not-allowed;
#     }

#     .method-card.disabled:hover {
#         border-color: #e2e8f0;
#         box-shadow: none;
#         transform: none;
#     }

#     .method-header {
#         display: flex;
#         align-items: flex-start;
#         gap: 0.875rem;
#         margin-bottom: 0.875rem;
#     }

#     .method-icon {
#         width: 42px;
#         height: 42px;
#         border-radius: 10px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         flex-shrink: 0;
#     }

#     .method-title {
#         font-size: 0.9375rem;
#         font-weight: 600;
#         color: #0f172a;
#         line-height: 1.3;
#     }

#     .method-subtitle {
#         font-size: 0.75rem;
#         font-weight: 500;
#         margin-top: 2px;
#     }

#     .method-desc {
#         font-size: 0.8125rem;
#         color: #64748b;
#         line-height: 1.5;
#         margin-bottom: 1rem;
#         flex: 1;
#     }

#     .method-features {
#         display: flex;
#         flex-wrap: wrap;
#         gap: 0.375rem;
#         margin-bottom: 1rem;
#     }

#     .method-feature-tag {
#         font-size: 0.6875rem;
#         font-weight: 500;
#         padding: 4px 8px;
#         border-radius: 4px;
#         background: #f1f5f9;
#         color: #475569;
#     }

#     .method-card.disabled .method-feature-tag {
#         background: #f8fafc;
#         color: #94a3b8;
#     }

#     .method-footer {
#         display: flex;
#         align-items: center;
#         justify-content: space-between;
#         padding-top: 0.875rem;
#         border-top: 1px solid #f1f5f9;
#         margin-top: auto;
#     }

#     .method-status {
#         font-size: 0.75rem;
#         font-weight: 600;
#         display: flex;
#         align-items: center;
#         gap: 4px;
#     }

#     .method-status.available {
#         color: #22c55e;
#     }

#     .method-status.coming {
#         color: #94a3b8;
#     }

#     .method-arrow {
#         width: 28px;
#         height: 28px;
#         border-radius: 6px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         transition: all 0.15s;
#     }

#     .method-card:hover .method-arrow {
#         background: #f1f5f9;
#     }

#     .method-card.disabled .method-arrow {
#         display: none;
#     }


#     .activity-section {
#         margin-top: 2rem;
#         width: 100%;
#     }

#     .activity-card {
#         background: white;
#         border: 1px solid #e2e8f0;
#         border-radius: 12px;
#         overflow: hidden;
#         width: 100%;
#     }

#     .activity-header {
#         display: flex;
#         align-items: center;
#         justify-content: space-between;
#         padding: 1rem 1.5rem;
#         border-bottom: 1px solid #f1f5f9;
#     }

#     .activity-title {
#         font-size: 1rem;
#         font-weight: 700;
#         color: #0f172a;
#     }

#     .activity-tabs {
#         display: flex;
#         background: #f1f5f9;
#         padding: 4px;
#         border-radius: 8px;
#         gap: 4px;
#     }

#     .activity-tab {
#         display: flex;
#         align-items: center;
#         gap: 6px;
#         padding: 8px 16px;
#         font-size: 0.8125rem;
#         font-weight: 500;
#         color: #64748b;
#         background: transparent;
#         border: none;
#         border-radius: 6px;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .activity-tab:hover {
#         color: #475569;
#     }

#     .activity-tab.active {
#         background: white;
#         color: #0f172a;
#         box-shadow: 0 1px 3px rgba(0,0,0,0.08);
#     }

#     .activity-content {
#         padding: 1rem 1.5rem;
#     }

#     .activity-list {
#         display: flex;
#         flex-direction: column;
#         gap: 0.75rem;
#     }

#     .activity-item {
#         display: grid;
#         grid-template-columns: auto 1fr auto auto;
#         align-items: center;
#         gap: 1rem;
#         padding: 1rem 1.25rem;
#         background: #f8fafc;
#         border: 1px solid #f1f5f9;
#         border-radius: 10px;
#         cursor: pointer;
#         transition: all 0.15s;
#     }

#     .activity-item:hover {
#         background: #f1f5f9;
#         border-color: #e2e8f0;
#     }

#     .activity-icon {
#         width: 40px;
#         height: 40px;
#         border-radius: 10px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         flex-shrink: 0;
#     }

#     .activity-icon.corrosion {
#         background: #eef2ff;
#         color: #6366f1;
#     }

#     .activity-icon.fatigue {
#         background: #fff7ed;
#         color: #f97316;
#     }

#     .activity-info {
#         min-width: 0;
#     }

#     .activity-name {
#         font-size: 0.875rem;
#         font-weight: 600;
#         color: #0f172a;
#         white-space: nowrap;
#         overflow: hidden;
#         text-overflow: ellipsis;
#         margin-bottom: 4px;
#     }

#     .activity-meta {
#         display: flex;
#         align-items: center;
#         gap: 8px;
#         font-size: 0.75rem;
#         color: #94a3b8;
#     }

#     .activity-tag {
#         color: #6366f1;
#         font-weight: 500;
#     }

#     .activity-tag.fatigue {
#         color: #f97316;
#     }

#     .activity-result {
#         font-size: 1rem;
#         font-weight: 700;
#         color: #22c55e;
#         min-width: 50px;
#         text-align: right;
#     }

#     .activity-result.pending {
#         font-size: 0.75rem;
#         font-weight: 500;
#         color: #94a3b8;
#         background: #e2e8f0;
#         padding: 4px 10px;
#         border-radius: 4px;
#     }

#     .activity-arrow {
#         color: #cbd5e1;
#         transition: all 0.15s;
#     }

#     .activity-item:hover .activity-arrow {
#         color: #94a3b8;
#         transform: translateX(2px);
#     }

#     .activity-footer {
#         padding: 1rem 1.5rem;
#         border-top: 1px solid #f1f5f9;
#         text-align: center;
#     }

#     .activity-link {
#         display: inline-flex;
#         align-items: center;
#         gap: 6px;
#         font-size: 0.8125rem;
#         font-weight: 600;
#         cursor: pointer;
#         transition: gap 0.15s;
#     }

#     .activity-link:hover {
#         gap: 10px;
#     }

#     .activity-link.corrosion {
#         color: #6366f1;
#     }

#     .activity-link.fatigue {
#         color: #f97316;
#     }

#     .activity-empty {
#         padding: 3rem;
#         text-align: center;
#     }

#     .activity-empty-icon {
#         width: 56px;
#         height: 56px;
#         background: #f1f5f9;
#         border-radius: 12px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         margin: 0 auto 1rem;
#         color: #94a3b8;
#     }

#     .activity-empty-text {
#         font-size: 0.875rem;
#         color: #64748b;
#         margin-bottom: 1rem;
#     }
#     </style>
#     ''')
    
#     # Define analysis methods by category
#     # Define analysis methods by category - 3 cards each
#     ANALYSIS_CATEGORIES = {
#         'Corrosion Analysis': [
#             {
#                 'name': 'Local Metal Loss',
#                 'subtitle': 'API 579 Part 5',
#                 'desc': 'Wall thickness grid analysis for localized corrosion and remaining life calculation.',
#                 'icon': 'grid_on',
#                 'color': '#6366f1',
#                 'bg': '#eef2ff',
#                 'features': ['Wall thickness grids', 'Remaining life', 'Batch processing'],
#                 'enabled': True,
#                 'action': lambda: ui.navigate.to('/corrosion/lml')
#             },
#             {
#                 'name': 'General Metal Loss',
#                 'subtitle': 'API 579 Part 4',
#                 'desc': 'Assessment for uniform thinning and general corrosion defects.',
#                 'icon': 'blur_on',
#                 'color': '#0ea5e9',
#                 'bg': '#f0f9ff',
#                 'features': ['B31G / RSTRENG', 'MAWP calculation', 'Uniform thinning'],
#                 'enabled': False
#             },
#             {
#                 'name': 'Pitting Corrosion',
#                 'subtitle': 'API 579 Part 6',
#                 'desc': 'Assessment for pitting damage with statistical characterization.',
#                 'icon': 'scatter_plot',
#                 'color': '#8b5cf6',
#                 'bg': '#f5f3ff',
#                 'features': ['Pit mapping', 'EVA analysis', 'Interaction rules'],
#                 'enabled': False
#             }
#         ],
#         'Fracture Mechanics': [
#             {
#                 'name': 'Fatigue Analysis',
#                 'subtitle': 'BS7910 Crack Growth',
#                 'desc': 'Crack growth assessment with FAD diagram and Paris law integration.',
#                 'icon': 'timeline',
#                 'color': '#f97316',
#                 'bg': '#fff7ed',
#                 'features': ['Paris law', 'FAD assessment', 'Batch processing'],
#                 'enabled': True,
#                 'action': lambda: ui.navigate.to('/fatigue')
#             },
#             {
#                 'name': 'Fracture Assessment',
#                 'subtitle': 'API 579 Part 9',
#                 'desc': 'Failure assessment diagram for crack-like flaws evaluation.',
#                 'icon': 'ssid_chart',
#                 'color': '#ef4444',
#                 'bg': '#fef2f2',
#                 'features': ['FAD Level 2/3', 'Lr/Kr calculation', 'Safety factors'],
#                 'enabled': False
#             },
#             {
#                 'name': 'Hydrogen Damage',
#                 'subtitle': 'API 579 Part 7',
#                 'desc': 'Assessment for hydrogen-induced cracking and blistering.',
#                 'icon': 'bubble_chart',
#                 'color': '#ec4899',
#                 'bg': '#fdf2f8',
#                 'features': ['HIC / SOHIC', 'Blister assessment', 'FFS evaluation'],
#                 'enabled': False
#             }
#         ]
#     }

    
#     # Header
#     with ui.element('header').classes('app-header w-full'):
#         with ui.element('div').classes('header-inner'):
#             # Logo
#             with ui.element('div').classes('header-logo'):
#                 with ui.element('div').classes('header-logo-icon'):
#                     ui.icon('analytics', size='xs')
#                 ui.label('Tower').classes('header-logo-text')
#                 ui.label('Analysis Platform').classes('header-logo-subtitle')
            
#             # Navigation
#             with ui.element('nav').classes('header-nav'):
#                 with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/corrosion/lml')):
#                     ui.icon('grid_on', size='xs')
#                     ui.label('Corrosion')
                
#                 with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/fatigue')):
#                     ui.icon('timeline', size='xs')
#                     ui.label('Fatigue')
                
#                 # with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/corrosion/lml/batch')):
#                 #     ui.icon('batch_prediction', size='xs')
#                 #     ui.label('Batch')
            
#             # Actions
#             with ui.element('div').classes('header-actions'):
#                 with ui.element('button').classes('header-icon-btn').on('click', lambda: ui.notify('Documentation coming soon', type='info')):
#                     ui.icon('menu_book', size='xs')
                
#                 with ui.element('button').classes('header-icon-btn').on('click', lambda: ui.notify('Settings coming soon', type='info')):
#                     ui.icon('settings', size='xs')
                
#                 ui.element('div').classes('header-divider')
                
#                 ui.label('v2.0').classes('header-version')
    
#     # Main content
#     # with ui.column().classes('w-full min-h-screen bg-gray-50'):
#     #     with ui.element('div').classes('content-container w-full py-8'):
#     with ui.element('div').classes('dashboard-page'):
#         with ui.element('div').classes('main-content'):
            
#             # # Hero section
#             # with ui.element('div').classes('hero-gradient w-full py-12 px-8 mb-8 shadow-xl'):
#             #     # System status badge
#             #     with ui.row().classes('hero-status'):
#             #         ui.element('div').classes('hero-status-dot')
#             #         ui.label('System Operational').classes('hero-status-text')
                
#             #     with ui.column().classes('text-white relative z-10'):
#             #         ui.label('Welcome back').classes('text-lg opacity-90')
#             #         ui.label('Pipeline Integrity Analysis').classes('text-4xl font-bold mb-2')
                    
#             #         # Stats row
#             #         with ui.row().classes('gap-8 mt-8'):
#             #             try:
#             #                 # Corrosion stats
#             #                 sessions = ctx.session_service.get_recent(limit=100)
#             #                 corrosion_complete = len([s for s in sessions if s.get('current_results')])
                            
#             #                 # Batch stats
#             #                 batches = ctx.batch_service.list_batch_sessions(limit=100)
#             #                 batch_count = len(batches)
                            
#             #                 # Fatigue stats
#             #                 try:
#             #                     fatigue_sessions = ctx.fatigue_service.list_sessions_with_status() or []
#             #                     fatigue_count = len(fatigue_sessions)
#             #                     fatigue_complete = len([s for s in fatigue_sessions if s.get('status') == 'complete'])
#             #                 except:
#             #                     fatigue_count = 0
#             #                     fatigue_complete = 0
                            
#             #                 stats = [
#             #                     ('Corrosion Sessions', len(sessions), 'grid_on'),
#             #                     ('Corrosion Batches', batch_count, 'batch_prediction'),
#             #                     ('Fatigue Sessions', fatigue_count, 'timeline'),
#             #                     ('Total Complete', corrosion_complete + fatigue_complete, 'check_circle'),
#             #                 ]
#             #             except:
#             #                 stats = [
#             #                     ('Corrosion Sessions', 0, 'grid_on'),
#             #                     ('Corrosion Batches', 0, 'batch_prediction'),
#             #                     ('Fatigue Sessions', 0, 'timeline'),
#             #                     ('Total Complete', 0, 'check_circle'),
#             #                 ]
                        
#             #             for label, count, icon in stats:
#             #                 with ui.column().classes('items-center'):
#             #                     ui.icon(icon).classes('text-3xl mb-1 opacity-80')
#             #                     ui.label(str(count)).classes('text-2xl font-bold')
#             #                     ui.label(label).classes('text-sm opacity-80')
            

#             # Hero section
#             # with ui.element('div').classes('hero-gradient w-full py-10 px-8 mb-8'):
#             #     # System status badge
#             #     with ui.element('div').classes('hero-status'):
#             #         ui.element('div').classes('hero-status-dot')
#             #         ui.label('System Operational').classes('hero-status-text')
                
#             #     with ui.column().classes('hero-content gap-0'):
#             #         ui.label('Welcome back').classes('hero-greeting')
#             #         ui.label('Pipeline Integrity Analysis').classes('hero-title')
                    
#             #         # Stats row
#             #         try:
#             #             sessions = ctx.session_service.get_recent(limit=100)
#             #             corrosion_count = len(sessions)
#             #             corrosion_complete = len([s for s in sessions if s.get('current_results')])
#             #             corrosion_pending = corrosion_count - corrosion_complete
                        
#             #             batches = ctx.batch_service.list_batch_sessions(limit=100)
#             #             batch_count = len(batches)
                        
#             #             fatigue_sessions = ctx.fatigue_service.list_sessions_with_status() or []
#             #             fatigue_count = len(fatigue_sessions)
#             #             fatigue_complete = len([s for s in fatigue_sessions if s.get('status') == 'complete'])
                        
#             #             total_complete = corrosion_complete + fatigue_complete
#             #             total_sessions = corrosion_count + fatigue_count
#             #             success_rate = int((total_complete / total_sessions * 100) if total_sessions > 0 else 0)
                        
#             #             # Find sessions needing attention (stale or pending)
#             #             needs_attention = corrosion_pending + len([s for s in fatigue_sessions if s.get('status') != 'complete'])
#             #         except:
#             #             corrosion_count = corrosion_complete = batch_count = fatigue_count = fatigue_complete = 0
#             #             total_complete = success_rate = needs_attention = 0
                    
#             #         with ui.element('div').classes('hero-stats'):
#             #             # Corrosion stat
#             #             with ui.element('div').classes('hero-stat'):
#             #                 with ui.element('div').classes('hero-stat-header'):
#             #                     with ui.element('div').classes('hero-stat-icon'):
#             #                         ui.icon('grid_on', size='xs')
#             #                     ui.label('Corrosion').classes('hero-stat-label')
#             #                 ui.label(str(corrosion_count)).classes('hero-stat-value')
#             #                 if corrosion_complete > 0:
#             #                     with ui.element('div').classes('hero-stat-sub'):
#             #                         ui.icon('check_circle', size='xs')
#             #                         ui.label(f'{corrosion_complete} calculated')
                        
#             #             # Batch stat
#             #             with ui.element('div').classes('hero-stat'):
#             #                 with ui.element('div').classes('hero-stat-header'):
#             #                     with ui.element('div').classes('hero-stat-icon'):
#             #                         ui.icon('batch_prediction', size='xs')
#             #                     ui.label('Batches').classes('hero-stat-label')
#             #                 ui.label(str(batch_count)).classes('hero-stat-value')
#             #                 with ui.element('div').classes('hero-stat-sub neutral'):
#             #                     ui.label('jobs processed')
                        
#             #             # Fatigue stat
#             #             with ui.element('div').classes('hero-stat'):
#             #                 with ui.element('div').classes('hero-stat-header'):
#             #                     with ui.element('div').classes('hero-stat-icon'):
#             #                         ui.icon('timeline', size='xs')
#             #                     ui.label('Fatigue').classes('hero-stat-label')
#             #                 ui.label(str(fatigue_count)).classes('hero-stat-value')
#             #                 if fatigue_complete > 0:
#             #                     with ui.element('div').classes('hero-stat-sub'):
#             #                         ui.icon('check_circle', size='xs')
#             #                         ui.label(f'{fatigue_complete} complete')
                        
#             #             # Success rate stat
#             #             with ui.element('div').classes('hero-stat'):
#             #                 with ui.element('div').classes('hero-stat-header'):
#             #                     with ui.element('div').classes('hero-stat-icon'):
#             #                         ui.icon('percent', size='xs')
#             #                     ui.label('Success Rate').classes('hero-stat-label')
#             #                 ui.label(f'{success_rate}%').classes('hero-stat-value')
#             #                 with ui.element('div').classes('hero-stat-sub'):
#             #                     ui.label(f'{total_complete} of {corrosion_count + fatigue_count} complete')
                    
#             #         # Insight row (optional - only show if there are pending sessions)
#             #         if needs_attention > 0:
#             #             with ui.element('div').classes('hero-insight'):
#             #                 with ui.element('div').classes('hero-insight-icon'):
#             #                     ui.icon('schedule', size='xs')
#             #                 ui.label(f'{needs_attention} sessions pending calculation').classes('hero-insight-text')
#             #                 ui.label('View ->').classes('hero-insight-link').on('click', lambda: ui.navigate.to('/corrosion/lml'))

#             # Hero section
#             with ui.element('div').classes('hero-gradient w-full py-10 px-8 mb-8'):
#                 # System status badge
#                 with ui.element('div').classes('hero-status'):
#                     ui.element('div').classes('hero-status-dot')
#                     ui.label('System Operational').classes('hero-status-text')
                
#                 with ui.column().classes('hero-content gap-0'):
#                     ui.label('Welcome back').classes('hero-greeting')
#                     ui.label('Pipeline Integrity Analysis').classes('hero-title')
                    
#                     # Stats calculation
#                     try:
#                         # Corrosion - all sessions (includes batch-created)
#                         all_sessions = ctx.session_service.get_recent(limit=500)
#                         corrosion_total = len(all_sessions)
#                         corrosion_calculated = len([s for s in all_sessions if s.get('current_results')])
                        
#                         # Batch stats
#                         batches = ctx.batch_service.list_batch_sessions(limit=100)
#                         batch_count = len(batches)
#                         batch_files_total = sum(b.get('total_files', 0) for b in batches)
#                         batch_files_complete = sum(b.get('completed', 0) for b in batches)
                        
#                         # Fatigue - all sessions
#                         fatigue_sessions = ctx.fatigue_service.list_sessions_with_status() or []
#                         fatigue_total = len(fatigue_sessions)
#                         fatigue_calculated = len([s for s in fatigue_sessions if s.get('status') == 'complete'])
                        
#                         # Overall stats
#                         total_analyses = corrosion_total + fatigue_total
#                         total_calculated = corrosion_calculated + fatigue_calculated
#                         success_rate = int((total_calculated / total_analyses * 100) if total_analyses > 0 else 0)
                        
#                         # Pending
#                         pending_count = total_analyses - total_calculated
#                     except:
#                         corrosion_total = corrosion_calculated = 0
#                         batch_count = batch_files_total = batch_files_complete = 0
#                         fatigue_total = fatigue_calculated = 0
#                         total_analyses = total_calculated = success_rate = pending_count = 0
                    
#                     with ui.element('div').classes('hero-stats'):
#                         # Total Analyses
#                         with ui.element('div').classes('hero-stat'):
#                             with ui.element('div').classes('hero-stat-header'):
#                                 with ui.element('div').classes('hero-stat-icon'):
#                                     ui.icon('assessment', size='xs')
#                                 ui.label('Total ').classes('hero-stat-label')
#                             ui.label(str(total_analyses)).classes('hero-stat-value')
#                             with ui.element('div').classes('hero-stat-sub'):
#                                 ui.icon('check_circle', size='xs')
#                                 ui.label(f'{total_calculated} calculated')
                        
#                         # Corrosion
#                         with ui.element('div').classes('hero-stat'):
#                             with ui.element('div').classes('hero-stat-header'):
#                                 with ui.element('div').classes('hero-stat-icon'):
#                                     ui.icon('grid_on', size='xs')
#                                 ui.label('Corrosion').classes('hero-stat-label')
#                             ui.label(str(corrosion_total)).classes('hero-stat-value')
#                             with ui.element('div').classes('hero-stat-sub'):
#                                 ui.label(f'{corrosion_calculated} calculated')
                        
#                         # Fatigue
#                         with ui.element('div').classes('hero-stat'):
#                             with ui.element('div').classes('hero-stat-header'):
#                                 with ui.element('div').classes('hero-stat-icon'):
#                                     ui.icon('timeline', size='xs')
#                                 ui.label('Fatigue').classes('hero-stat-label')
#                             ui.label(str(fatigue_total)).classes('hero-stat-value')
#                             with ui.element('div').classes('hero-stat-sub'):
#                                 ui.label(f'{fatigue_calculated} calculated')
                        
#                         # Batch Jobs
#                         with ui.element('div').classes('hero-stat'):
#                             with ui.element('div').classes('hero-stat-header'):
#                                 with ui.element('div').classes('hero-stat-icon'):
#                                     ui.icon('batch_prediction', size='xs')
#                                 ui.label('Batch Jobs').classes('hero-stat-label')
#                             ui.label(str(batch_count)).classes('hero-stat-value')
#                             if batch_files_total > 0:
#                                 with ui.element('div').classes('hero-stat-sub'):
#                                     ui.label(f'{batch_files_complete}/{batch_files_total} files')
#                             else:
#                                 with ui.element('div').classes('hero-stat-sub neutral'):
#                                     ui.label('no files yet')
                    
#                     # Insight row
#                     if pending_count > 0:
#                         with ui.element('div').classes('hero-insight'):
#                             with ui.element('div').classes('hero-insight-icon'):
#                                 ui.icon('schedule', size='xs')
#                             ui.label(f'{pending_count} sessions pending calculation').classes('hero-insight-text')
#                             ui.label('View ->').classes('hero-insight-link').on('click', lambda: ui.navigate.to('/corrosion/lml'))

#             # Quick Actions Bar
#             with ui.element('div').classes('quick-actions-bar mb-8'):
#                 ui.label('Quick Actions').classes('qa-label')
#                 ui.element('div').classes('qa-divider')
                
#                 with ui.row().classes('qa-buttons'):
#                     with ui.element('button').classes('qa-btn primary').on('click', lambda: ui.navigate.to('/corrosion/lml')):
#                         ui.icon('grid_on', size='xs')
#                         ui.label('Corrosion')
                    
#                     with ui.element('button').classes('qa-btn primary').on('click', lambda: ui.navigate.to('/fatigue')):
#                         ui.icon('timeline', size='xs')
#                         ui.label('Fatigue')
                    
#                     with ui.element('button').classes('qa-btn').on('click', lambda: ui.navigate.to('/corrosion/lml/batch')):
#                         ui.icon('upload_file', size='xs')
#                         ui.label('Batch Import')
            
#             # Analysis Methods with Tabs
#             # ui.label('Analysis Methods').classes('text-xl font-bold text-gray-800 mb-4')
            
#             # with ui.tabs().classes('w-full') as tabs:
#             #     tab_refs = {}
#             #     for category in ANALYSIS_CATEGORIES.keys():
#             #         tab_refs[category] = ui.tab(category)
            
#             # with ui.tab_panels(tabs, value=tab_refs['Corrosion Analysis']).classes('w-full bg-transparent').style('background: transparent; box-shadow: none;'):
#             #     for category, methods in ANALYSIS_CATEGORIES.items():
#             #         with ui.tab_panel(tab_refs[category]).classes('p-0'):
#             #             with ui.element('div').classes('card-row pt-4'):
#             #                 for method in methods:
#             #                     create_method_card(method, ctx)
            
#             ui.label('Analysis Methods').classes('section-title mb-4')

#             with ui.tabs().classes('w-full') as tabs:
#                 tab_refs = {}
#                 for category in ANALYSIS_CATEGORIES.keys():
#                     tab_refs[category] = ui.tab(category)

#             with ui.tab_panels(tabs, value=tab_refs['Corrosion Analysis']).classes('w-full bg-transparent').style('background: transparent; box-shadow: none;'):
#                 for category, methods in ANALYSIS_CATEGORIES.items():
#                     with ui.tab_panel(tab_refs[category]).classes('p-0 pt-4'):
#                         with ui.element('div').classes('methods-grid'):
#                             for method in methods:
#                                 _build_method_card(method)
                                
#             # Recent Activity
#             with ui.element('div').classes('w-full mt-8'):
#                 create_recent_activity_section(ctx)


# # def create_method_card(method, ctx):
# #     """Create method card with original beautiful design."""
# #     card_classes = 'feature-card card-hover cursor-pointer'
# #     if not method['enabled']:
# #         card_classes = 'feature-card coming-soon'
    
# #     card = ui.element('div').classes(card_classes)
    
# #     if method['enabled'] and method.get('action'):
# #         card.on('click', method['action'])
    
# #     with card:
# #         with ui.element('div').classes('feature-card'):
# #             # Colored top accent
# #             ui.element('div').classes(f'h-2 bg-gradient-to-r {method["color"]}')
            
# #             with ui.column().classes('p-6 card-content'):
# #                 with ui.row().classes('items-start justify-between mb-4'):
# #                     with ui.column():
# #                         ui.label(method['name']).classes('text-xl font-bold text-gray-900')
# #                         ui.label(method['subtitle']).classes(f'text-sm {method["icon_color"]} font-medium')
# #                     ui.icon(method['icon']).classes(f'text-3xl {method["icon_color"]}')
                
# #                 ui.label(method['description']).classes('text-gray-600 mb-4 leading-relaxed flex-grow')
                
# #                 # Features list
# #                 with ui.column().classes('gap-2 mb-4'):
# #                     for feature in method['features']:
# #                         with ui.row().classes('items-center gap-2'):
# #                             icon_color = 'text-green-500' if method['enabled'] else 'text-gray-400'
# #                             ui.icon('check').classes(f'{icon_color} text-sm')
# #                             ui.label(feature).classes('text-sm text-gray-700')
                
# #                 # Action row
# #                 with ui.row().classes('items-center justify-between pt-4 border-t mt-auto'):
# #                     if method['enabled']:
# #                         ui.label('Available').classes('text-sm text-green-600')
# #                         ui.icon('arrow_forward').classes(method['icon_color'])
# #                     else:
# #                         ui.label('Coming Soon').classes('text-sm text-gray-500')
# #                         ui.icon('lock').classes('text-gray-400')


# def _build_method_card(method: dict):
#     """Build a method card."""
#     card_cls = 'method-card' if method.get('enabled') else 'method-card disabled'
#     action = method.get('action', lambda: None) if method.get('enabled') else lambda: None
    
#     with ui.element('div').classes(card_cls).on('click', action):
#         # Header with icon and title
#         with ui.row().classes('method-header'):
#             with ui.element('div').classes('method-icon').style(f'background: {method["bg"]}; color: {method["color"]};'):
#                 ui.icon(method['icon'], size='sm')
            
#             with ui.column().classes('gap-0 min-w-0'):
#                 ui.label(method['name']).classes('method-title')
#                 ui.label(method['subtitle']).classes('method-subtitle').style(f'color: {method["color"]};')
        
#         # Description
#         ui.label(method['desc']).classes('method-desc')
        
#         # Feature tags
#         with ui.row().classes('method-features'):
#             for feat in method['features']:
#                 ui.label(feat).classes('method-feature-tag')
        
#         # Footer
#         with ui.row().classes('method-footer'):
#             if method.get('enabled'):
#                 with ui.row().classes('method-status available'):
#                     ui.icon('check_circle', size='xs')
#                     ui.label('Available')
#             else:
#                 with ui.row().classes('method-status coming'):
#                     ui.icon('lock', size='xs')
#                     ui.label('Coming Soon')
            
#             with ui.element('div').classes('method-arrow'):
#                 ui.icon('arrow_forward', size='xs').classes('text-slate-400')


# # def create_recent_activity_section(ctx):
# #     """Create recent activity section with both corrosion and fatigue."""
# #     ui.label('Recent Activity').classes('text-xl font-bold text-gray-800 mb-4')
    
# #     with ui.card().classes('feature-card p-4'):
# #         # Tabs for different analysis types
# #         with ui.tabs().classes('w-full') as activity_tabs:
# #             corrosion_tab = ui.tab('Corrosion', icon='grid_on')
# #             fatigue_tab = ui.tab('Fatigue', icon='timeline')
        
# #         with ui.tab_panels(activity_tabs, value=corrosion_tab).classes('w-full'):
# #             # Corrosion recent
# #             with ui.tab_panel(corrosion_tab):
# #                 _build_corrosion_activity(ctx)
            
# #             # Fatigue recent
# #             with ui.tab_panel(fatigue_tab):
# #                 _build_fatigue_activity(ctx)

# def create_recent_activity_section(ctx):
#     """Create recent activity section with toggle tabs."""
    
#     state = {'active_tab': 'corrosion'}
    
#     # Pre-fetch data
#     try:
#         recent_corrosion = ctx.session_service.get_recent(limit=5)
#     except:
#         recent_corrosion = []
    
#     try:
#         recent_fatigue = ctx.fatigue_service.list_sessions_with_status()[:5]
#     except:
#         recent_fatigue = []
    
#     with ui.element('div').classes('activity-section'):
#         with ui.element('div').classes('activity-card'):
#             header = ui.element('div').classes('activity-header')
#             content = ui.element('div').classes('activity-content')
#             footer = ui.element('div').classes('activity-footer')
            
#             def switch_tab(tab: str):
#                 state['active_tab'] = tab
#                 refresh()
            
#             def refresh():
#                 header.clear()
#                 content.clear()
#                 footer.clear()
                
#                 with header:
#                     ui.label('Recent Activity').classes('activity-title')
                    
#                     with ui.element('div').classes('activity-tabs'):
#                         corr_cls = 'activity-tab active' if state['active_tab'] == 'corrosion' else 'activity-tab'
#                         fat_cls = 'activity-tab active' if state['active_tab'] == 'fatigue' else 'activity-tab'
                        
#                         with ui.element('button').classes(corr_cls).on('click', lambda: switch_tab('corrosion')):
#                             ui.icon('grid_on', size='xs')
#                             ui.label('Corrosion')
                        
#                         with ui.element('button').classes(fat_cls).on('click', lambda: switch_tab('fatigue')):
#                             ui.icon('timeline', size='xs')
#                             ui.label('Fatigue')
                
#                 with content:
#                     with ui.element('div').classes('activity-list'):
#                         if state['active_tab'] == 'corrosion':
#                             if recent_corrosion:
#                                 for session in recent_corrosion:
#                                     _build_corrosion_item(session)
#                             else:
#                                 _build_empty_state('corrosion')
#                         else:
#                             if recent_fatigue:
#                                 for session in recent_fatigue:
#                                     _build_fatigue_item(session)
#                             else:
#                                 _build_empty_state('fatigue')
                
#                 with footer:
#                     if state['active_tab'] == 'corrosion' and recent_corrosion:
#                         with ui.element('div').classes('activity-link corrosion').on('click', lambda: ui.navigate.to('/corrosion/lml')):
#                             ui.label('View All Corrosion Sessions')
#                             ui.icon('arrow_forward', size='xs')
#                     elif state['active_tab'] == 'fatigue' and recent_fatigue:
#                         with ui.element('div').classes('activity-link fatigue').on('click', lambda: ui.navigate.to('/fatigue')):
#                             ui.label('View All Fatigue Sessions')
#                             ui.icon('arrow_forward', size='xs')
            
#             refresh()


# def _build_corrosion_item(session: dict):
#     """Build corrosion activity item."""
#     import json
    
#     name = session.get('name', 'Unnamed')
    
#     # Parse pipe type
#     pipe_type = None
#     inputs_data = session.get('current_inputs')
#     if inputs_data:
#         if isinstance(inputs_data, str):
#             try:
#                 inputs_data = json.loads(inputs_data)
#             except:
#                 inputs_data = {}
#         if isinstance(inputs_data, dict):
#             pipe_type = inputs_data.get('pipe_type')
    
#     # Parse remaining life
#     remaining_life = None
#     results_data = session.get('current_results')
#     if results_data:
#         if isinstance(results_data, str):
#             try:
#                 results_data = json.loads(results_data)
#             except:
#                 results_data = {}
#         if isinstance(results_data, dict):
#             remaining_life = results_data.get('min_remaining_life') or results_data.get('min_rl')
#             if remaining_life is None:
#                 values = [results_data.get(k) for k in ['ep_remaining_life_years', 'ip_remaining_life_years', 'min_rl_cf_bottom_years', 'min_rl_cf_top_years'] if results_data.get(k)]
#                 if values:
#                     remaining_life = min(values)
    
#     # Date
#     date_str = ''
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         date_str = created.strftime('%b %d, %H:%M')
#     except:
#         date_str = str(session.get('created_at', ''))[:10]
    
#     nav_url = f'/corrosion/lml/session/{session.get("id")}/calc'
    
#     with ui.element('div').classes('activity-item').on('click', lambda: ui.navigate.to(nav_url)):
#         with ui.element('div').classes('activity-icon corrosion'):
#             ui.icon('grid_on', size='sm')
        
#         with ui.element('div').classes('activity-info'):
#             ui.label(name).classes('activity-name').tooltip(name)
#             with ui.element('div').classes('activity-meta'):
#                 ui.label(date_str)
#                 if pipe_type:
#                     ui.label(f'• {pipe_type}').classes('activity-tag')
        
#         if remaining_life is not None:
#             ui.label(f'{remaining_life:.0f}y').classes('activity-result')
#         else:
#             ui.label('Pending').classes('activity-result pending')
        
#         ui.icon('chevron_right', size='sm').classes('activity-arrow')


# def _build_fatigue_item(session: dict):
#     """Build fatigue activity item."""
#     name = session.get('name', 'Unnamed')
#     life_years = session.get('remaining_life_years')
#     has_batch = session.get('batch_id')
    
#     # Date
#     date_str = ''
#     created = session.get('created_at')
#     if created:
#         try:
#             created_dt = datetime.fromisoformat(str(created).replace('Z', '+00:00'))
#             date_str = created_dt.strftime('%b %d, %H:%M')
#         except:
#             date_str = str(created)[:10]
    
#     nav_url = f'/fatigue/session/{session.get("id")}'
    
#     with ui.element('div').classes('activity-item').on('click', lambda: ui.navigate.to(nav_url)):
#         with ui.element('div').classes('activity-icon fatigue'):
#             ui.icon('timeline', size='sm')
        
#         with ui.element('div').classes('activity-info'):
#             ui.label(name).classes('activity-name').tooltip(name)
#             with ui.element('div').classes('activity-meta'):
#                 ui.label(date_str)
#                 if has_batch:
#                     ui.label('• In Batch').classes('activity-tag fatigue')
        
#         if life_years is not None:
#             ui.label(f'{life_years:.0f}y').classes('activity-result')
#         else:
#             ui.label('Pending').classes('activity-result pending')
        
#         ui.icon('chevron_right', size='sm').classes('activity-arrow')


# def _build_empty_state(activity_type: str):
#     """Build empty state."""
#     with ui.column().classes('activity-empty items-center'):
#         with ui.element('div').classes('activity-empty-icon'):
#             ui.icon('inbox')
        
#         if activity_type == 'corrosion':
#             ui.label('No corrosion sessions yet').classes('activity-empty-text')
#             ui.button('Start Analysis', icon='add', on_click=lambda: ui.navigate.to('/corrosion/lml')).props('unelevated').classes('bg-slate-800')
#         else:
#             ui.label('No fatigue sessions yet').classes('activity-empty-text')
#             ui.button('Start Analysis', icon='add', on_click=lambda: ui.navigate.to('/fatigue')).props('unelevated').classes('bg-slate-800')

# # def _build_corrosion_activity(ctx):
# #     """Build corrosion recent activity list."""
# #     import json
    
# #     recent = ctx.session_service.get_recent(limit=5)
    
# #     if recent:
# #         with ui.column().classes('gap-2'):
# #             for session in recent:
# #                 # Get pipe type from inputs
# #                 pipe_type = None
# #                 tube_type = None
# #                 inputs_data = session.get('current_inputs')
# #                 if inputs_data:
# #                     if isinstance(inputs_data, str):
# #                         try:
# #                             inputs_data = json.loads(inputs_data)
# #                         except:
# #                             inputs_data = {}
# #                     if isinstance(inputs_data, dict):
# #                         pipe_type = inputs_data.get('pipe_type')
# #                         if pipe_type and 'main' in pipe_type.lower():
# #                             tube_type = inputs_data.get('config_base_joint')
                
# #                 # Get remaining life
# #                 remaining_life = None
# #                 results_data = session.get('current_results')
# #                 if results_data:
# #                     if isinstance(results_data, str):
# #                         try:
# #                             results_data = json.loads(results_data)
# #                         except:
# #                             results_data = {}
# #                     if isinstance(results_data, dict):
# #                         remaining_life = results_data.get('min_remaining_life') or results_data.get('min_rl')
# #                         if remaining_life is None:
# #                             # Try to find minimum from all analysis types
# #                             values = []
# #                             for key in ['ep_remaining_life_years', 'ip_remaining_life_years', 
# #                                        'min_rl_cf_bottom_years', 'min_rl_cf_top_years']:
# #                                 val = results_data.get(key)
# #                                 if val is not None and isinstance(val, (int, float)):
# #                                     values.append(val)
# #                             if values:
# #                                 remaining_life = min(values)
                
# #                 has_results = bool(session.get('current_results'))
                
# #                 with ui.card().classes('w-full activity-item cursor-pointer p-0').props('flat bordered').on(
# #                     'click', lambda s=session: ui.navigate.to(f'/corrosion/lml/session/{s["id"]}/calc')
# #                 ):
# #                     with ui.row().classes('w-full items-center px-3 py-3 gap-2'):
# #                         # Status dot
# #                         dot_color = 'bg-green-500' if has_results else 'bg-gray-300'
# #                         ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
                        
# #                         # Icon
# #                         with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-indigo-50 flex-shrink-0'):
# #                             ui.icon('grid_on', size='xs').classes('text-indigo-600')
                        
# #                         # Content
# #                         with ui.column().classes('flex-grow gap-0 min-w-0'):
# #                             ui.label(session['name']).classes('text-sm font-medium text-gray-800 truncate').tooltip(session['name'])
                            
# #                             with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
# #                                 created = datetime.fromisoformat(session['created_at'])
# #                                 ui.label(created.strftime('%b %d, %H:%M'))
# #                                 if pipe_type:
# #                                     if tube_type:
# #                                         ui.label(f'• {pipe_type} ({tube_type})').classes('text-indigo-500')
# #                                     else:
# #                                         ui.label(f'• {pipe_type}').classes('text-indigo-500')
                        
# #                         # Remaining life or status
# #                         if remaining_life is not None:
# #                             ui.label(f'{remaining_life:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
# #                         elif has_results:
# #                             ui.label('Calculated').classes('text-xs font-medium text-green-600 flex-shrink-0')
                        
# #                         # Arrow
# #                         ui.icon('chevron_right', size='xs').classes('text-gray-400 flex-shrink-0')
        
# #         ui.separator().classes('my-3')
# #         with ui.row().classes('justify-center'):
# #             ui.button('View All Corrosion Sessions', icon='arrow_forward').props('flat').on(
# #                 'click', lambda: ui.navigate.to('/corrosion/lml')
# #             ).classes('text-indigo-600')
# #     else:
# #         with ui.column().classes('items-center py-8'):
# #             ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
# #             ui.label('No recent corrosion analyses').classes('text-gray-500')
# #             ui.button('Start Analysis', icon='add', 
# #                      on_click=lambda: ui.navigate.to('/corrosion/lml')).props('flat').classes('text-indigo-600 mt-2')


# # def _build_fatigue_activity(ctx):
# #     """Build fatigue recent activity list."""
# #     try:
# #         recent = ctx.fatigue_service.list_sessions_with_status()[:5]
# #     except:
# #         recent = []
    
# #     if recent:
# #         with ui.column().classes('gap-2'):
# #             for session in recent:
# #                 life_years = session.get('remaining_life_years')
# #                 status = session.get('status', 'pending')
                
# #                 with ui.card().classes('w-full activity-item cursor-pointer p-0').props('flat bordered').on(
# #                     'click', lambda s=session: ui.navigate.to(f'/fatigue/session/{s["id"]}')
# #                 ):
# #                     with ui.row().classes('w-full items-center px-3 py-3 gap-2'):
# #                         # Status dot
# #                         if status == 'complete':
# #                             dot_color = 'bg-green-500'
# #                         elif status == 'stale':
# #                             dot_color = 'bg-amber-500'
# #                         else:
# #                             dot_color = 'bg-gray-300'
# #                         ui.element('div').classes(f'w-1.5 h-5 rounded-full {dot_color} flex-shrink-0')
                        
# #                         # Icon
# #                         with ui.element('div').classes('w-6 h-6 rounded flex items-center justify-center bg-orange-50 flex-shrink-0'):
# #                             ui.icon('timeline', size='xs').classes('text-orange-600')
                        
# #                         # Content
# #                         with ui.column().classes('flex-grow gap-0 min-w-0'):
# #                             ui.label(session.get('name', 'Unnamed')).classes('text-sm font-medium text-gray-800 truncate').tooltip(session.get('name', 'Unnamed'))
                            
# #                             with ui.row().classes('items-center gap-2 text-[11px] text-gray-500'):
# #                                 created = session.get('created_at')
# #                                 if created:
# #                                     try:
# #                                         created_dt = datetime.fromisoformat(str(created).replace('Z', '+00:00'))
# #                                         ui.label(created_dt.strftime('%b %d, %H:%M'))
# #                                     except:
# #                                         ui.label(str(created)[:10])
                                
# #                                 if session.get('batch_id'):
# #                                     ui.label('• In Batch').classes('text-blue-500')
                        
# #                         # Life years or status
# #                         if life_years is not None:
# #                             ui.label(f'{life_years:.0f}y').classes('text-sm font-semibold text-green-600 flex-shrink-0')
# #                         elif status == 'complete':
# #                             ui.label('Complete').classes('text-xs font-medium text-green-600 flex-shrink-0')
# #                         elif status == 'stale':
# #                             ui.label('Stale').classes('text-xs font-medium text-amber-600 flex-shrink-0')
                        
# #                         # Arrow
# #                         ui.icon('chevron_right', size='xs').classes('text-gray-400 flex-shrink-0')
        
# #         ui.separator().classes('my-3')
# #         with ui.row().classes('justify-center'):
# #             ui.button('View All Fatigue Sessions', icon='arrow_forward').props('flat').on(
# #                 'click', lambda: ui.navigate.to('/fatigue')
# #             ).classes('text-orange-600')
# #     else:
# #         with ui.column().classes('items-center py-8'):
# #             ui.icon('inbox').classes('text-5xl text-gray-300 mb-2')
# #             ui.label('No recent fatigue analyses').classes('text-gray-500')
# #             ui.button('Start Fatigue Analysis', icon='add', 
# #                      on_click=lambda: ui.navigate.to('/fatigue')).props('flat').classes('text-orange-600 mt-2')



































# screens/dashboard.py
from nicegui import ui
from ..screens import screen
from datetime import datetime
import json
from pathlib import Path

@screen('/')
def dashboard_screen(ctx):
    # Custom styles
    ui.add_head_html('''
    <style>

    /* Reset body margins and set full background */
    body, html {
        margin: 0;
        padding: 0;
        background: #f8fafc;
    }

    /* NiceGUI container reset */
    .nicegui-content {
        padding: 0 !important;
        margin: 0 !important;
        background: #f8fafc;
    }

    /* Main page background */
    .q-page {
        background: #f8fafc !important;
        padding: 0 !important;
    }

    /* Full page wrapper */
    .dashboard-page {
        background: #f8fafc;
        min-height: 100vh;
        width: 100%;
    }

    /* Content container */
    /* Content container - responsive */
    .content-container {
        width: 100%;
        margin: 0 auto;
        padding: 0 1.5rem;
        max-width: 1400px;
    }

    /* Main content area - responsive */
    .main-content {
        padding: 2rem 1.5rem;
        margin: 0 auto;
        max-width: calc(1400px + 3rem);
    }

    /* 1920px viewport */
    @media (max-width: 1920px) {
        .content-container,
        .main-content {
            max-width: calc(1200px + 3rem);
        }
    }

    /* 1536px viewport */
    @media (max-width: 1536px) {
        .content-container,
        .main-content {
            max-width: calc(1050px + 2.5rem);
            padding: 1.5rem 1.25rem;
        }
    }

    /* 1280px and below */
    @media (max-width: 1280px) {
        .content-container,
        .main-content {
            max-width: calc(960px + 2.5rem);
        }
    }

    .app-header {
        background: white;
        border-bottom: 1px solid #e2e8f0;
        position: sticky;
        top: 0;
        z-index: 100;
    }

    .header-inner {
        max-width: calc(1400px + 3rem);
        width: 100%;
        margin: 0 auto;
        padding: 0 1.5rem;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }

    /* 1920px viewport */
    @media (max-width: 1920px) {
        .header-inner {
            max-width: calc(1200px + 3rem);
        }
    }

    /* 1536px viewport */
    @media (max-width: 1536px) {
        .header-inner {
            max-width: calc(1050px + 2.5rem);
            padding: 0 1.25rem;
        }
    }

    /* 1280px and below */
    @media (max-width: 1280px) {
        .header-inner {
            max-width: calc(960px + 2.5rem);
        }
    }

    .header-logo {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .header-logo-icon {
        width: 36px;
        height: 36px;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
    }

    .header-logo-text {
        font-size: 1.125rem;
        font-weight: 700;
        color: #0f172a;
    }

    .header-logo-subtitle {
        font-size: 0.75rem;
        color: #64748b;
        margin-left: 8px;
        padding-left: 8px;
        border-left: 1px solid #e2e8f0;
    }

    .header-nav {
        display: flex;
        align-items: center;
        gap: 2px;
    }

    .header-nav-btn {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 14px;
        font-size: 0.8125rem;
        font-weight: 500;
        color: #64748b;
        background: transparent;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.15s;
    }

    .header-nav-btn:hover {
        background: #f1f5f9;
        color: #0f172a;
    }

    .header-nav-btn.active {
        background: #f1f5f9;
        color: #0f172a;
    }

    .header-divider {
        width: 1px;
        height: 24px;
        background: #e2e8f0;
        margin: 0 8px;
    }

    .header-actions {
        display: flex;
        align-items: center;
        gap: 2px;
    }

    .header-icon-btn {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 36px;
        height: 36px;
        color: #64748b;
        background: transparent;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.15s;
    }

    .header-icon-btn:hover {
        background: #f1f5f9;
        color: #0f172a;
    }

    .header-version {
        font-size: 0.625rem;
        font-weight: 600;
        color: #94a3b8;
        background: #f1f5f9;
        padding: 4px 8px;
        border-radius: 4px;
        margin-left: 4px;
    }

    .hero-gradient {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        border-radius: 16px;
        position: relative;
        overflow: hidden;
    }

    .hero-gradient::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
        border-radius: 50%;
    }

    .hero-status {
        position: absolute;
        top: 1.25rem;
        right: 1.25rem;
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        background: rgba(34, 197, 94, 0.15);
        border-radius: 20px;
        z-index: 10;
    }

    .hero-status-dot {
        width: 6px;
        height: 6px;
        background: #4ade80;
        border-radius: 50%;
        animation: pulse-dot 2s ease-in-out infinite;
    }

    @keyframes pulse-dot {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    .hero-status-text {
        font-size: 0.625rem;
        font-weight: 600;
        color: #4ade80;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .hero-content {
        position: relative;
        z-index: 10;
    }

    .hero-greeting {
        font-size: 1.2rem;
        color: rgba(255,255,255,0.6);
        margin-bottom: 0.25rem;
    }

    .hero-title {
        font-size: 1.7rem;
        font-weight: 700;
        color: white;
        margin-bottom: 1.5rem;
    }

    .hero-stats {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
    }

    .hero-stat {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem 1.25rem;
    }

    /* Responsive stats */
    @media (max-width: 1536px) {
        .hero-stats {
            gap: 0.75rem;
        }
        
        .hero-stat {
            padding: 0.875rem 1rem;
        }
        
        .hero-stat-value {
            font-size: 1.25rem;
        }
        
        .hero-stat-icon {
            width: 24px;
            height: 24px;
        }
        
        .hero-stat-label,
        .hero-stat-sub {
            font-size: 0.625rem;
        }
    }

    @media (max-width: 900px) {
        .hero-stats {
            grid-template-columns: repeat(2, 1fr);
        }
    }

    @media (max-width: 500px) {
        .hero-stats {
            grid-template-columns: 1fr;
        }
    }

    .hero-stat-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 0.5rem;
    }

    .hero-stat-icon {
        width: 28px;
        height: 28px;
        background: rgba(255,255,255,0.1);
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: rgba(255,255,255,0.7);
    }

    .hero-stat-label {
        font-size: 0.6875rem;
        color: rgba(255,255,255,0.5);
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    .hero-stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: white;
        line-height: 1;
    }

    .hero-stat-sub {
        font-size: 0.6875rem;
        color: #4ade80;
        margin-top: 0.375rem;
        display: flex;
        align-items: center;
        gap: 4px;
    }

    .hero-stat-sub.neutral {
        color: rgba(255,255,255,0.5);
    }

    .hero-divider {
        width: 1px;
        background: rgba(255,255,255,0.1);
        align-self: stretch;
        margin: 0 0.5rem;
    }

    .hero-insight {
        margin-top: 1.25rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255,255,255,0.1);
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .hero-insight-icon {
        width: 32px;
        height: 32px;
        background: rgba(251, 191, 36, 0.15);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fbbf24;
    }

    .hero-insight-text {
        font-size: 0.8125rem;
        color: rgba(255,255,255,0.7);
    }

    .hero-insight-link {
        font-size: 0.75rem;
        font-weight: 600;
        color: #818cf8;
        margin-left: auto;
        cursor: pointer;
        transition: color 0.15s;
    }

    .hero-insight-link:hover {
        color: #a5b4fc;
    }


    .card-hover {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid transparent;
    }
    .card-hover:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        border-color: rgba(99, 102, 241, 0.1);
    }
    .feature-card {
        background: white;
        border-radius: 12px;
        overflow: hidden;
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    .card-content {
        flex-grow: 1;
        display: flex;
        flex-direction: column;
    }
    .card-row {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.5rem;
    }
    @media (max-width: 1280px) {
        .card-row {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    @media (max-width: 768px) {
        .card-row {
            grid-template-columns: 1fr;
        }
    }
    .coming-soon {
        opacity: 0.6;
        cursor: not-allowed;
    }
    .coming-soon:hover {
        transform: none !important;
    }
    .quick-action:hover {
        background: rgba(99, 102, 241, 0.05);
    }
    .content-container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 0 1.5rem;
    }
    .activity-item {
        transition: all 0.15s ease;
    }
    .activity-item:hover {
        background-color: #f8fafc;
    }

    .quick-actions-bar {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    .qa-label {
        font-size: 0.9375rem;
        font-weight: 600;
        color: #1e293b;
    }

    .qa-divider {
        width: 1px;
        height: 24px;
        background: #e2e8f0;
    }

    .qa-buttons {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .qa-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        padding: 8px 20px;
        min-width: 120px;
        border-radius: 8px;
        font-size: 0.8125rem;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.15s ease;
        border: 1px solid transparent;
        background: #f1f5f9;
        color: #475569;
    }

    .qa-btn:hover {
        background: #e2e8f0;
        color: #1e293b;
    }

    .qa-btn.primary {
        background: #1e293b;
        color: white;
        border-color: #1e293b;
    }

    .qa-btn.primary:hover {
        background: #0f172a;
    }

    .hero-status {
        position: absolute;
        top: 1.5rem;
        right: 1.5rem;
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        background: rgba(34, 197, 94, 0.15);
        border-radius: 20px;
        z-index: 10;
    }

    .hero-status-dot {
        width: 6px;
        height: 6px;
        background: #4ade80;
        border-radius: 50%;
        animation: pulse-dot 2s ease-in-out infinite;
    }

    @keyframes pulse-dot {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    .hero-status-text {
        font-size: 0.6875rem;
        font-weight: 500;
        color: #4ade80;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    .section-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 1.125rem;
        font-weight: 700;
        color: #0f172a;
    }

    .methods-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1rem;
    }

    @media (max-width: 1024px) {
        .methods-grid { grid-template-columns: repeat(2, 1fr); }
    }

    @media (max-width: 640px) {
        .methods-grid { grid-template-columns: 1fr; }
    }

    .method-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        cursor: pointer;
        transition: all 0.2s ease;
        display: flex;
        flex-direction: column;
        height: 100%;
    }

    .method-card:hover {
        border-color: #cbd5e1;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        transform: translateY(-2px);
    }

    .method-card.disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .method-card.disabled:hover {
        border-color: #e2e8f0;
        box-shadow: none;
        transform: none;
    }

    .method-header {
        display: flex;
        align-items: flex-start;
        gap: 0.875rem;
        margin-bottom: 0.875rem;
    }

    .method-icon {
        width: 42px;
        height: 42px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .method-title {
        font-size: 0.9375rem;
        font-weight: 600;
        color: #0f172a;
        line-height: 1.3;
    }

    .method-subtitle {
        font-size: 0.75rem;
        font-weight: 500;
        margin-top: 2px;
    }

    .method-desc {
        font-size: 0.8125rem;
        color: #64748b;
        line-height: 1.5;
        margin-bottom: 1rem;
        flex: 1;
    }

    .method-features {
        display: flex;
        flex-wrap: wrap;
        gap: 0.375rem;
        margin-bottom: 1rem;
    }

    .method-feature-tag {
        font-size: 0.6875rem;
        font-weight: 500;
        padding: 4px 8px;
        border-radius: 4px;
        background: #f1f5f9;
        color: #475569;
    }

    .method-card.disabled .method-feature-tag {
        background: #f8fafc;
        color: #94a3b8;
    }

    .method-footer {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-top: 0.875rem;
        border-top: 1px solid #f1f5f9;
        margin-top: auto;
    }

    .method-status {
        font-size: 0.75rem;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 4px;
    }

    .method-status.available {
        color: #22c55e;
    }

    .method-status.coming {
        color: #94a3b8;
    }

    .method-arrow {
        width: 28px;
        height: 28px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: all 0.15s;
    }

    .method-card:hover .method-arrow {
        background: #f1f5f9;
    }

    .method-card.disabled .method-arrow {
        display: none;
    }


    .activity-section {
        margin-top: 2rem;
        width: 100%;
    }

    .activity-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        overflow: hidden;
        width: 100%;
    }

    .activity-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1rem 1.5rem;
        border-bottom: 1px solid #f1f5f9;
    }

    .activity-title {
        font-size: 1rem;
        font-weight: 700;
        color: #0f172a;
    }

    .activity-tabs {
        display: flex;
        background: #f1f5f9;
        padding: 4px;
        border-radius: 8px;
        gap: 4px;
    }

    .activity-tab {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        font-size: 0.8125rem;
        font-weight: 500;
        color: #64748b;
        background: transparent;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.15s;
    }

    .activity-tab:hover {
        color: #475569;
    }

    .activity-tab.active {
        background: white;
        color: #0f172a;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    .activity-content {
        padding: 1rem 1.5rem;
    }

    .activity-list {
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
    }

    .activity-item {
        display: grid;
        grid-template-columns: auto 1fr auto auto;
        align-items: center;
        gap: 1rem;
        padding: 1rem 1.25rem;
        background: #f8fafc;
        border: 1px solid #f1f5f9;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.15s;
    }

    .activity-item:hover {
        background: #f1f5f9;
        border-color: #e2e8f0;
    }

    .activity-icon {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .activity-icon.corrosion {
        background: #eef2ff;
        color: #6366f1;
    }

    .activity-icon.fatigue {
        background: #fff7ed;
        color: #f97316;
    }

    .activity-info {
        min-width: 0;
    }

    .activity-name {
        font-size: 0.875rem;
        font-weight: 600;
        color: #0f172a;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-bottom: 4px;
    }

    .activity-meta {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.75rem;
        color: #94a3b8;
    }

    .activity-tag {
        color: #6366f1;
        font-weight: 500;
    }

    .activity-tag.fatigue {
        color: #f97316;
    }

    .activity-result {
        font-size: 1rem;
        font-weight: 700;
        color: #22c55e;
        min-width: 50px;
        text-align: right;
    }

    .activity-result.pending {
        font-size: 0.75rem;
        font-weight: 500;
        color: #94a3b8;
        background: #e2e8f0;
        padding: 4px 10px;
        border-radius: 4px;
    }

    .activity-arrow {
        color: #cbd5e1;
        transition: all 0.15s;
    }

    .activity-item:hover .activity-arrow {
        color: #94a3b8;
        transform: translateX(2px);
    }

    .activity-footer {
        padding: 1rem 1.5rem;
        border-top: 1px solid #f1f5f9;
        text-align: center;
    }

    .activity-link {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.8125rem;
        font-weight: 600;
        cursor: pointer;
        transition: gap 0.15s;
    }

    .activity-link:hover {
        gap: 10px;
    }

    .activity-link.corrosion {
        color: #6366f1;
    }

    .activity-link.fatigue {
        color: #f97316;
    }

    .activity-empty {
        padding: 3rem;
        text-align: center;
    }

    .activity-empty-icon {
        width: 56px;
        height: 56px;
        background: #f1f5f9;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 1rem;
        color: #94a3b8;
    }

    .activity-empty-text {
        font-size: 0.875rem;
        color: #64748b;
        margin-bottom: 1rem;
    }

    /* Responsive hero */
    @media (max-width: 1536px) {
        .hero-gradient {
            padding: 1.75rem 1.5rem;
        }
        
        .hero-title {
            font-size: 1.5rem;
            margin-bottom: 1.25rem;
        }
        
        .hero-greeting {
            font-size: 1rem;
        }
    }

    /* Responsive methods grid */
    @media (max-width: 1536px) {
        .methods-grid {
            gap: 0.75rem;
        }
        
        .method-card {
            padding: 1rem;
        }
        
        .method-title {
            font-size: 0.875rem;
        }
        
        .method-desc {
            font-size: 0.75rem;
            margin-bottom: 0.75rem;
        }
        
        .method-icon {
            width: 36px;
            height: 36px;
        }
    }

    /* Responsive quick actions */
    @media (max-width: 1536px) {
        .quick-actions-bar {
            padding: 0.75rem 1.25rem;
        }
        
        .qa-btn {
            padding: 6px 16px;
            min-width: 100px;
            font-size: 0.75rem;
        }
        
        .qa-label {
            font-size: 0.875rem;
        }
    }

    /* Responsive activity */
    @media (max-width: 1536px) {
        .activity-header {
            padding: 0.875rem 1.25rem;
        }
        
        .activity-content {
            padding: 0.75rem 1.25rem;
        }
        
        .activity-item {
            padding: 0.75rem 1rem;
            gap: 0.75rem;
        }
        
        .activity-icon {
            width: 36px;
            height: 36px;
        }
        
        .activity-name {
            font-size: 0.8125rem;
        }
        
        .activity-result {
            font-size: 0.875rem;
        }
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    .animate-pulse {
        animation: pulse 1.5s ease-in-out infinite;
    }

    </style>
    ''')
    
    ui.add_head_html('''
    <style>
    .changelog-card.q-card {
        border-radius: 12px !important;
        overflow: hidden !important;
    }
    .changelog-card > .q-card__section {
        padding: 0 !important;
    }
    </style>
    ''')
    # ==================================================================
    # STATE - starts empty, will be populated async
    # ==================================================================
    state = {
        'loading': True,
        'corrosion_sessions': [],
        'batches': [],
        'fatigue_sessions': [],
    }

    # Define analysis methods by category
    # Define analysis methods by category - 3 cards each
    ANALYSIS_CATEGORIES = {
        'Corrosion Analysis': [
            {
                'name': 'Local Metal Loss',
                'subtitle': 'API 579 Part 5',
                'desc': 'Wall thickness grid analysis for localized corrosion and remaining life calculation.',
                'icon': 'grid_on',
                'color': '#6366f1',
                'bg': '#eef2ff',
                'features': ['Wall thickness grids', 'Remaining life', 'Batch processing'],
                'enabled': True,
                'action': lambda: ui.navigate.to('/corrosion/lml')
            },
            {
                'name': 'General Metal Loss',
                'subtitle': 'API 579 Part 4',
                'desc': 'Assessment for uniform thinning and general corrosion defects.',
                'icon': 'blur_on',
                'color': '#0ea5e9',
                'bg': '#f0f9ff',
                'features': ['B31G / RSTRENG', 'MAWP calculation', 'Uniform thinning'],
                'enabled': False
            },
            {
                'name': 'Pitting Corrosion',
                'subtitle': 'API 579 Part 6',
                'desc': 'Assessment for pitting damage with statistical characterization.',
                'icon': 'scatter_plot',
                'color': '#8b5cf6',
                'bg': '#f5f3ff',
                'features': ['Pit mapping', 'EVA analysis', 'Interaction rules'],
                'enabled': False
            }
        ],
        'Fracture Mechanics': [
            {
                'name': 'Fatigue Analysis',
                'subtitle': 'BS7910 Crack Growth',
                'desc': 'Crack growth assessment with FAD diagram and Paris law integration.',
                'icon': 'timeline',
                'color': '#f97316',
                'bg': '#fff7ed',
                'features': ['Paris law', 'FAD assessment', 'Batch processing'],
                'enabled': True,
                'action': lambda: ui.navigate.to('/fatigue')
            },
            {
                'name': 'Fracture Assessment',
                'subtitle': 'API 579 Part 9',
                'desc': 'Failure assessment diagram for crack-like flaws evaluation.',
                'icon': 'ssid_chart',
                'color': '#ef4444',
                'bg': '#fef2f2',
                'features': ['FAD Level 2/3', 'Lr/Kr calculation', 'Safety factors'],
                'enabled': False
            },
            {
                'name': 'Hydrogen Damage',
                'subtitle': 'API 579 Part 7',
                'desc': 'Assessment for hydrogen-induced cracking and blistering.',
                'icon': 'bubble_chart',
                'color': '#ec4899',
                'bg': '#fdf2f8',
                'features': ['HIC / SOHIC', 'Blister assessment', 'FFS evaluation'],
                'enabled': False
            }
        ]
    }

    
    # Header
    with ui.element('header').classes('app-header w-full'):
        with ui.element('div').classes('header-inner'):
            # Logo
            with ui.element('div').classes('header-logo'):
                with ui.element('div').classes('header-logo-icon'):
                    ui.icon('analytics', size='xs')
                ui.label('Tower').classes('header-logo-text')
                ui.label('Analysis Platform').classes('header-logo-subtitle')
            
            # Navigation
            with ui.element('nav').classes('header-nav'):
                with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/corrosion/lml')):
                    ui.icon('grid_on', size='xs')
                    ui.label('Corrosion')
                
                with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/fatigue')):
                    ui.icon('timeline', size='xs')
                    ui.label('Fatigue')
                
                # with ui.element('button').classes('header-nav-btn').on('click', lambda: ui.navigate.to('/corrosion/lml/batch')):
                #     ui.icon('batch_prediction', size='xs')
                #     ui.label('Batch')
            
            # Actions
            with ui.element('div').classes('header-actions'):
                with ui.element('button').classes('header-icon-btn').on('click', lambda: ui.notify('Documentation coming soon', type='info')):
                    ui.icon('menu_book', size='xs')
                
                with ui.element('button').classes('header-icon-btn').on('click', lambda: _show_settings_dialog()):
                    ui.icon('settings', size='xs')
                
                ui.element('div').classes('header-divider')
                
                # ui.label('v2.0').classes('header-version')
                ui.label(f'v{_get_version()}').classes('header-version').style(
                    'cursor: pointer;'
                ).on('click', lambda: _show_version_dialog()).tooltip('View changelog')
    
    # Main content
    with ui.element('div').classes('dashboard-page'):
        with ui.element('div').classes('main-content'):
            

            # Hero section
            with ui.element('div').classes('hero-gradient w-full py-10 px-8 mb-8'):
                # System status badge
                with ui.element('div').classes('hero-status'):
                    ui.element('div').classes('hero-status-dot')
                    ui.label('System Operational').classes('hero-status-text')
                
                with ui.column().classes('hero-content gap-0'):
                    ui.label('Welcome back').classes('hero-greeting')
                    ui.label('Pipeline Integrity Analysis').classes('hero-title')
                    
                    # # Stats calculation
                    # try:
                    #     # Corrosion - all sessions (includes batch-created)
                    #     all_sessions = ctx.session_service.get_recent(limit=500)
                    #     corrosion_total = len(all_sessions)
                    #     corrosion_calculated = len([s for s in all_sessions if s.get('current_results')])
                        
                    #     # Batch stats
                    #     batches = ctx.batch_service.list_batch_sessions(limit=100)
                    #     batch_count = len(batches)
                    #     batch_files_total = sum(b.get('total_files', 0) for b in batches)
                    #     batch_files_complete = sum(b.get('completed', 0) for b in batches)
                        
                    #     # Fatigue - all sessions
                    #     fatigue_sessions = ctx.fatigue_service.list_sessions_with_status() or []
                    #     fatigue_total = len(fatigue_sessions)
                    #     fatigue_calculated = len([s for s in fatigue_sessions if s.get('status') == 'complete'])
                        
                    #     # Overall stats
                    #     total_analyses = corrosion_total + fatigue_total
                    #     total_calculated = corrosion_calculated + fatigue_calculated
                    #     success_rate = int((total_calculated / total_analyses * 100) if total_analyses > 0 else 0)
                        
                    #     # Pending
                    #     pending_count = total_analyses - total_calculated
                    # except:
                    #     corrosion_total = corrosion_calculated = 0
                    #     batch_count = batch_files_total = batch_files_complete = 0
                    #     fatigue_total = fatigue_calculated = 0
                    #     total_analyses = total_calculated = success_rate = pending_count = 0
                    
                    # with ui.element('div').classes('hero-stats'):
                    #     # Total Analyses
                    #     with ui.element('div').classes('hero-stat'):
                    #         with ui.element('div').classes('hero-stat-header'):
                    #             with ui.element('div').classes('hero-stat-icon'):
                    #                 ui.icon('assessment', size='xs')
                    #             ui.label('Total ').classes('hero-stat-label')
                    #         ui.label(str(total_analyses)).classes('hero-stat-value')
                    #         with ui.element('div').classes('hero-stat-sub'):
                    #             ui.icon('check_circle', size='xs')
                    #             ui.label(f'{total_calculated} calculated')
                        
                    #     # Corrosion
                    #     with ui.element('div').classes('hero-stat'):
                    #         with ui.element('div').classes('hero-stat-header'):
                    #             with ui.element('div').classes('hero-stat-icon'):
                    #                 ui.icon('grid_on', size='xs')
                    #             ui.label('Corrosion').classes('hero-stat-label')
                    #         ui.label(str(corrosion_total)).classes('hero-stat-value')
                    #         with ui.element('div').classes('hero-stat-sub'):
                    #             ui.label(f'{corrosion_calculated} calculated')
                        
                    #     # Fatigue
                    #     with ui.element('div').classes('hero-stat'):
                    #         with ui.element('div').classes('hero-stat-header'):
                    #             with ui.element('div').classes('hero-stat-icon'):
                    #                 ui.icon('timeline', size='xs')
                    #             ui.label('Fatigue').classes('hero-stat-label')
                    #         ui.label(str(fatigue_total)).classes('hero-stat-value')
                    #         with ui.element('div').classes('hero-stat-sub'):
                    #             ui.label(f'{fatigue_calculated} calculated')
                        
                    #     # Batch Jobs
                    #     with ui.element('div').classes('hero-stat'):
                    #         with ui.element('div').classes('hero-stat-header'):
                    #             with ui.element('div').classes('hero-stat-icon'):
                    #                 ui.icon('batch_prediction', size='xs')
                    #             ui.label('Batch Jobs').classes('hero-stat-label')
                    #         ui.label(str(batch_count)).classes('hero-stat-value')
                    #         if batch_files_total > 0:
                    #             with ui.element('div').classes('hero-stat-sub'):
                    #                 ui.label(f'{batch_files_complete}/{batch_files_total} files')
                    #         else:
                    #             with ui.element('div').classes('hero-stat-sub neutral'):
                    #                 ui.label('no files yet')
                    
                    # # Insight row
                    # if pending_count > 0:
                    #     with ui.element('div').classes('hero-insight'):
                    #         with ui.element('div').classes('hero-insight-icon'):
                    #             ui.icon('schedule', size='xs')
                    #         ui.label(f'{pending_count} sessions pending calculation').classes('hero-insight-text')
                    #         ui.label('View ->').classes('hero-insight-link').on('click', lambda: ui.navigate.to('/corrosion/lml'))
                    stats_container = ui.element('div').classes('hero-stats')
                    insight_container = ui.element('div')

            # Quick Actions Bar
            with ui.element('div').classes('quick-actions-bar mb-8'):
                ui.label('Quick Actions').classes('qa-label')
                ui.element('div').classes('qa-divider')
                
                with ui.row().classes('qa-buttons'):
                    with ui.element('button').classes('qa-btn primary').on('click', lambda: ui.navigate.to('/corrosion/lml')):
                        ui.icon('grid_on', size='xs')
                        ui.label('Corrosion')
                    
                    with ui.element('button').classes('qa-btn primary').on('click', lambda: ui.navigate.to('/fatigue')):
                        ui.icon('timeline', size='xs')
                        ui.label('Fatigue')
                    
                    with ui.element('button').classes('qa-btn').on('click', lambda: ui.navigate.to('/corrosion/lml/batch')):
                        ui.icon('upload_file', size='xs')
                        ui.label('Batch Import')
            
            
            ui.label('Analysis Methods').classes('section-title mb-4')

            with ui.tabs().classes('w-full') as tabs:
                tab_refs = {}
                for category in ANALYSIS_CATEGORIES.keys():
                    tab_refs[category] = ui.tab(category)

            with ui.tab_panels(tabs, value=tab_refs['Corrosion Analysis']).classes('w-full bg-transparent').style('background: transparent; box-shadow: none;'):
                for category, methods in ANALYSIS_CATEGORIES.items():
                    with ui.tab_panel(tab_refs[category]).classes('p-0 pt-4'):
                        with ui.element('div').classes('methods-grid'):
                            for method in methods:
                                _build_method_card(method)
                                
            # Recent Activity
            # with ui.element('div').classes('w-full mt-8'):
            #     create_recent_activity_section(ctx)
            # with ui.element('div').classes('w-full mt-8'):
            #     create_recent_activity_section(ctx, all_corrosion_sessions, all_fatigue_sessions)
            activity_container = ui.element('div').classes('w-full mt-8')

    # ==================================================================
    # ASYNC DATA LOADING
    # ==================================================================
    async def load_data():
        """Load data asynchronously after page renders."""
        # Fetch all data
        try:
            state['corrosion_sessions'] = ctx.session_service.get_recent(limit=500)
        except:
            state['corrosion_sessions'] = []
        
        try:
            state['batches'] = ctx.batch_service.list_batch_sessions(limit=100)
        except:
            state['batches'] = []
        
        try:
            state['fatigue_sessions'] = ctx.fatigue_service.list_sessions_with_status() or []
        except:
            state['fatigue_sessions'] = []
        
        state['loading'] = False
        
        # Update UI
        _render_stats(stats_container, insight_container, state)
        _render_activity(activity_container, ctx, state)
    
    # Initial loading state
    _render_stats_loading(stats_container)
    _render_activity_loading(activity_container)
    
    # Trigger async load after page renders
    ui.timer(0.1, load_data, once=True)

def _render_stats_loading(container):
    """Show loading skeleton for stats."""
    container.clear()
    with container:
        for _ in range(4):
            with ui.element('div').classes('hero-stat'):
                with ui.element('div').classes('hero-stat-header'):
                    ui.element('div').classes('w-7 h-7 rounded bg-white/10 animate-pulse')
                    ui.element('div').classes('w-16 h-3 rounded bg-white/10 animate-pulse')
                ui.element('div').classes('w-12 h-8 rounded bg-white/10 animate-pulse mt-2')
                ui.element('div').classes('w-20 h-3 rounded bg-white/10 animate-pulse mt-2')


def _render_stats(stats_container, insight_container, state):
    """Render actual stats."""
    # Calculate
    corrosion_total = len(state['corrosion_sessions'])
    corrosion_calculated = len([s for s in state['corrosion_sessions'] if s.get('current_results')])
    
    batch_count = len(state['batches'])
    batch_files_total = sum(b.get('total_files', 0) for b in state['batches'])
    batch_files_complete = sum(b.get('completed', 0) for b in state['batches'])
    
    fatigue_total = len(state['fatigue_sessions'])
    fatigue_calculated = len([s for s in state['fatigue_sessions'] if s.get('status') == 'complete'])
    
    total_analyses = corrosion_total + fatigue_total
    total_calculated = corrosion_calculated + fatigue_calculated
    pending_count = total_analyses - total_calculated
    
    stats_container.clear()
    with stats_container:
        # Total Analyses
        with ui.element('div').classes('hero-stat'):
            with ui.element('div').classes('hero-stat-header'):
                with ui.element('div').classes('hero-stat-icon'):
                    ui.icon('assessment', size='xs')
                ui.label('Total').classes('hero-stat-label')
            ui.label(str(total_analyses)).classes('hero-stat-value')
            with ui.element('div').classes('hero-stat-sub'):
                ui.icon('check_circle', size='xs')
                ui.label(f'{total_calculated} calculated')
        
        # Corrosion
        with ui.element('div').classes('hero-stat'):
            with ui.element('div').classes('hero-stat-header'):
                with ui.element('div').classes('hero-stat-icon'):
                    ui.icon('grid_on', size='xs')
                ui.label('Corrosion').classes('hero-stat-label')
            ui.label(str(corrosion_total)).classes('hero-stat-value')
            with ui.element('div').classes('hero-stat-sub'):
                ui.label(f'{corrosion_calculated} calculated')
        
        # Fatigue
        with ui.element('div').classes('hero-stat'):
            with ui.element('div').classes('hero-stat-header'):
                with ui.element('div').classes('hero-stat-icon'):
                    ui.icon('timeline', size='xs')
                ui.label('Fatigue').classes('hero-stat-label')
            ui.label(str(fatigue_total)).classes('hero-stat-value')
            with ui.element('div').classes('hero-stat-sub'):
                ui.label(f'{fatigue_calculated} calculated')
        
        # Batch Jobs
        with ui.element('div').classes('hero-stat'):
            with ui.element('div').classes('hero-stat-header'):
                with ui.element('div').classes('hero-stat-icon'):
                    ui.icon('batch_prediction', size='xs')
                ui.label('Batch Jobs').classes('hero-stat-label')
            ui.label(str(batch_count)).classes('hero-stat-value')
            if batch_files_total > 0:
                with ui.element('div').classes('hero-stat-sub'):
                    ui.label(f'{batch_files_complete}/{batch_files_total} files')
            else:
                with ui.element('div').classes('hero-stat-sub neutral'):
                    ui.label('no files yet')
    
    # Insight row
    insight_container.clear()
    if pending_count > 0:
        with insight_container:
            with ui.element('div').classes('hero-insight'):
                with ui.element('div').classes('hero-insight-icon'):
                    ui.icon('schedule', size='xs')
                ui.label(f'{pending_count} sessions pending calculation').classes('hero-insight-text')
                ui.label('View ->').classes('hero-insight-link').on('click', lambda: ui.navigate.to('/corrosion/lml'))


def _render_activity_loading(container):
    """Show loading skeleton for activity."""
    container.clear()
    with container:
        with ui.element('div').classes('activity-section'):
            with ui.element('div').classes('activity-card'):
                with ui.element('div').classes('activity-header'):
                    ui.label('Recent Activity').classes('activity-title')
                    ui.element('div').classes('w-48 h-9 rounded-lg bg-gray-100 animate-pulse')
                
                with ui.element('div').classes('activity-content'):
                    with ui.element('div').classes('activity-list'):
                        for _ in range(3):
                            with ui.element('div').classes('activity-item'):
                                ui.element('div').classes('w-10 h-10 rounded-lg bg-gray-200 animate-pulse')
                                with ui.column().classes('flex-grow gap-2'):
                                    ui.element('div').classes('w-32 h-4 rounded bg-gray-200 animate-pulse')
                                    ui.element('div').classes('w-24 h-3 rounded bg-gray-100 animate-pulse')
                                ui.element('div').classes('w-8 h-5 rounded bg-gray-200 animate-pulse')


def _render_activity(container, ctx, state):
    """Render actual activity section."""
    container.clear()
    with container:
        create_recent_activity_section(ctx, state['corrosion_sessions'], state['fatigue_sessions'])

def _build_method_card(method: dict):
    """Build a method card."""
    card_cls = 'method-card' if method.get('enabled') else 'method-card disabled'
    action = method.get('action', lambda: None) if method.get('enabled') else lambda: None
    
    with ui.element('div').classes(card_cls).on('click', action):
        # Header with icon and title
        with ui.row().classes('method-header'):
            with ui.element('div').classes('method-icon').style(f'background: {method["bg"]}; color: {method["color"]};'):
                ui.icon(method['icon'], size='sm')
            
            with ui.column().classes('gap-0 min-w-0'):
                ui.label(method['name']).classes('method-title')
                ui.label(method['subtitle']).classes('method-subtitle').style(f'color: {method["color"]};')
        
        # Description
        ui.label(method['desc']).classes('method-desc')
        
        # Feature tags
        with ui.row().classes('method-features'):
            for feat in method['features']:
                ui.label(feat).classes('method-feature-tag')
        
        # Footer
        with ui.row().classes('method-footer'):
            if method.get('enabled'):
                with ui.row().classes('method-status available'):
                    ui.icon('check_circle', size='xs')
                    ui.label('Available')
            else:
                with ui.row().classes('method-status coming'):
                    ui.icon('lock', size='xs')
                    ui.label('Coming Soon')
            
            with ui.element('div').classes('method-arrow'):
                ui.icon('arrow_forward', size='xs').classes('text-slate-400')



# def create_recent_activity_section(ctx):
#     """Create recent activity section with toggle tabs."""
    
#     state = {'active_tab': 'corrosion'}
    
#     # Pre-fetch data
#     try:
#         recent_corrosion = ctx.session_service.get_recent(limit=5)
#     except:
#         recent_corrosion = []
    
#     try:
#         recent_fatigue = ctx.fatigue_service.list_sessions_with_status()[:5]
#     except:
#         recent_fatigue = []

def create_recent_activity_section(ctx, corrosion_sessions, fatigue_sessions):
    """Create recent activity section with toggle tabs."""
    
    state = {'active_tab': 'corrosion'}
    
    # Use passed data (already fetched)
    recent_corrosion = corrosion_sessions[:5]
    recent_fatigue = fatigue_sessions[:5]
    
    with ui.element('div').classes('activity-section'):
        with ui.element('div').classes('activity-card'):
            header = ui.element('div').classes('activity-header')
            content = ui.element('div').classes('activity-content')
            footer = ui.element('div').classes('activity-footer')
            
            def switch_tab(tab: str):
                state['active_tab'] = tab
                refresh()
            
            def refresh():
                header.clear()
                content.clear()
                footer.clear()
                
                with header:
                    ui.label('Recent Activity').classes('activity-title')
                    
                    with ui.element('div').classes('activity-tabs'):
                        corr_cls = 'activity-tab active' if state['active_tab'] == 'corrosion' else 'activity-tab'
                        fat_cls = 'activity-tab active' if state['active_tab'] == 'fatigue' else 'activity-tab'
                        
                        with ui.element('button').classes(corr_cls).on('click', lambda: switch_tab('corrosion')):
                            ui.icon('grid_on', size='xs')
                            ui.label('Corrosion')
                        
                        with ui.element('button').classes(fat_cls).on('click', lambda: switch_tab('fatigue')):
                            ui.icon('timeline', size='xs')
                            ui.label('Fatigue')
                
                with content:
                    with ui.element('div').classes('activity-list'):
                        if state['active_tab'] == 'corrosion':
                            if recent_corrosion:
                                for session in recent_corrosion:
                                    _build_corrosion_item(session)
                            else:
                                _build_empty_state('corrosion')
                        else:
                            if recent_fatigue:
                                for session in recent_fatigue:
                                    _build_fatigue_item(session)
                            else:
                                _build_empty_state('fatigue')
                
                with footer:
                    if state['active_tab'] == 'corrosion' and recent_corrosion:
                        with ui.element('div').classes('activity-link corrosion').on('click', lambda: ui.navigate.to('/corrosion/lml')):
                            ui.label('View All Corrosion Sessions')
                            ui.icon('arrow_forward', size='xs')
                    elif state['active_tab'] == 'fatigue' and recent_fatigue:
                        with ui.element('div').classes('activity-link fatigue').on('click', lambda: ui.navigate.to('/fatigue')):
                            ui.label('View All Fatigue Sessions')
                            ui.icon('arrow_forward', size='xs')
            
            refresh()


def _build_corrosion_item(session: dict):
    """Build corrosion activity item."""
    import json
    
    name = session.get('name', 'Unnamed')
    
    # Parse pipe type
    pipe_type = None
    inputs_data = session.get('current_inputs')
    if inputs_data:
        if isinstance(inputs_data, str):
            try:
                inputs_data = json.loads(inputs_data)
            except:
                inputs_data = {}
        if isinstance(inputs_data, dict):
            pipe_type = inputs_data.get('pipe_type')
    
    # Parse remaining life
    remaining_life = None
    results_data = session.get('current_results')
    if results_data:
        if isinstance(results_data, str):
            try:
                results_data = json.loads(results_data)
            except:
                results_data = {}
        if isinstance(results_data, dict):
            remaining_life = results_data.get('min_remaining_life') or results_data.get('min_rl')
            if remaining_life is None:
                values = [results_data.get(k) for k in ['ep_remaining_life_years', 'ip_remaining_life_years', 'min_rl_cf_bottom_years', 'min_rl_cf_top_years'] if results_data.get(k)]
                if values:
                    remaining_life = min(values)
    
    # Date
    date_str = ''
    try:
        created = datetime.fromisoformat(session['created_at'])
        date_str = created.strftime('%b %d, %H:%M')
    except:
        date_str = str(session.get('created_at', ''))[:10]
    
    nav_url = f'/corrosion/lml/session/{session.get("id")}/calc'
    
    with ui.element('div').classes('activity-item').on('click', lambda: ui.navigate.to(nav_url)):
        with ui.element('div').classes('activity-icon corrosion'):
            ui.icon('grid_on', size='sm')
        
        with ui.element('div').classes('activity-info'):
            ui.label(name).classes('activity-name').tooltip(name)
            with ui.element('div').classes('activity-meta'):
                ui.label(date_str)
                if pipe_type:
                    ui.label(f'• {pipe_type}').classes('activity-tag')
        
        if remaining_life is not None:
            ui.label(f'{remaining_life:.0f}y').classes('activity-result')
        else:
            ui.label('Pending').classes('activity-result pending')
        
        ui.icon('chevron_right', size='sm').classes('activity-arrow')


def _build_fatigue_item(session: dict):
    """Build fatigue activity item."""
    name = session.get('name', 'Unnamed')
    life_years = session.get('remaining_life_years')
    has_batch = session.get('batch_id')
    
    # Date
    date_str = ''
    created = session.get('created_at')
    if created:
        try:
            created_dt = datetime.fromisoformat(str(created).replace('Z', '+00:00'))
            date_str = created_dt.strftime('%b %d, %H:%M')
        except:
            date_str = str(created)[:10]
    
    nav_url = f'/fatigue/session/{session.get("id")}'
    
    with ui.element('div').classes('activity-item').on('click', lambda: ui.navigate.to(nav_url)):
        with ui.element('div').classes('activity-icon fatigue'):
            ui.icon('timeline', size='sm')
        
        with ui.element('div').classes('activity-info'):
            ui.label(name).classes('activity-name').tooltip(name)
            with ui.element('div').classes('activity-meta'):
                ui.label(date_str)
                if has_batch:
                    ui.label('• In Batch').classes('activity-tag fatigue')
        
        if life_years is not None:
            ui.label(f'{life_years:.0f}y').classes('activity-result')
        else:
            ui.label('Pending').classes('activity-result pending')
        
        ui.icon('chevron_right', size='sm').classes('activity-arrow')


def _build_empty_state(activity_type: str):
    """Build empty state."""
    with ui.column().classes('activity-empty items-center'):
        with ui.element('div').classes('activity-empty-icon'):
            ui.icon('inbox')
        
        if activity_type == 'corrosion':
            ui.label('No corrosion sessions yet').classes('activity-empty-text')
            ui.button('Start Analysis', icon='add', on_click=lambda: ui.navigate.to('/corrosion/lml')).props('unelevated').classes('bg-slate-800')
        else:
            ui.label('No fatigue sessions yet').classes('activity-empty-text')
            ui.button('Start Analysis', icon='add', on_click=lambda: ui.navigate.to('/fatigue')).props('unelevated').classes('bg-slate-800')


def _get_version() -> str:
    try:
        from build.version import get_version
        return get_version()
    except Exception:
        return '0.0.0'


def _get_changelog() -> list:
    import sys
    try:
        if getattr(sys, 'frozen', False):
            path = Path(sys._MEIPASS) / 'CHANGELOG.json'
        else:
            path = Path(__file__).parent.parent.parent / 'CHANGELOG.json'
        
        if path.exists():
            data = json.loads(path.read_text(encoding='utf-8'))
            return data.get('versions', [])
    except Exception:
        pass
    return []


def _show_version_dialog():
    version = _get_version()
    changelog = _get_changelog()
    
    with ui.dialog() as dialog, ui.card().style(
        'width: 520px; max-width: 520px; max-height: 80vh; padding: 0; '
        'display: flex; flex-direction: column; '
        'background: #0f172a;'
    ).props('flat').classes('changelog-card'):
        
        # Header
        with ui.element('div').style(
            'background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); '
            'padding: 24px 28px; flex-shrink: 0; width: 100%; box-sizing: border-box;'
        ):
            with ui.row().classes('items-center justify-between w-full'):
                with ui.row().classes('items-center gap-3'):
                    with ui.element('div').style(
                        'width: 40px; height: 40px; background: rgba(255,255,255,0.1); '
                        'border-radius: 10px; display: flex; align-items: center; '
                        'justify-content: center;'
                    ):
                        ui.icon('analytics', size='24px').classes('text-white')
                    with ui.column().classes('gap-0'):
                        ui.label('Tower').classes('text-lg font-bold text-white')
                        ui.label(f'Version {version}').classes('text-sm').style(
                            'color: rgba(255,255,255,0.6);'
                        )
                
                ui.button(icon='close', on_click=dialog.close).props(
                    'flat round dense'
                ).style('color: rgba(255,255,255,0.5);')
        
        # Content + Footer wrapper (white background covers the dark card)
        with ui.element('div').style(
            'flex: 1; display: flex; flex-direction: column; min-height: 0; '
            'background: white;'
        ):
            # Scrollable changelog
            with ui.element('div').style(
                'flex: 1; overflow-y: auto; padding: 20px 28px; min-height: 0;'
            ):
                if changelog:
                    for i, entry in enumerate(changelog):
                        if i > 0:
                            ui.element('div').classes('w-full h-px bg-gray-100 my-4')
                        
                        with ui.column().classes('w-full gap-2'):
                            with ui.row().classes('items-center gap-3'):
                                ui.label(f'v{entry["version"]}').classes(
                                    'text-sm font-bold text-white px-2 py-0.5 rounded'
                                ).style('background: #1e293b;')
                                ui.label(entry.get('date', '')).classes('text-xs text-gray-400')
                            
                            if entry.get('title'):
                                ui.label(entry['title']).classes(
                                    'text-sm font-semibold text-gray-800'
                                )
                            
                            for change in entry.get('changes', []):
                                with ui.element('div').style(
                                    'display: flex; gap: 8px; align-items: baseline;'
                                ):
                                    ui.icon('check_circle', size='14px').style(
                                        'color: #22c55e; flex-shrink: 0; margin-top: 2px;'
                                    )
                                    ui.label(change).style(
                                        'font-size: 0.875rem; color: #4b5563; line-height: 1.4;'
                                    )
                else:
                    with ui.column().classes('items-center py-8'):
                        ui.icon('info', size='32px').classes('text-gray-300')
                        ui.label('No changelog available').classes('text-sm text-gray-400')
            
            # Footer
            with ui.element('div').style(
                'padding: 16px 28px; border-top: 1px solid #f1f5f9; '
                'background: #f8fafc; flex-shrink: 0;'
            ):
                ui.label('Updates distributed via Google Drive').classes(
                    'text-xs text-gray-400'
                )
    
    dialog.open()




def _show_settings_dialog():
    with ui.dialog() as dialog, ui.card().style(
        'width: 480px; max-width: 480px; padding: 0 !important; '
        'overflow: hidden; display: flex; flex-direction: column; border-radius: 12px;'
    ).props('flat bordered'):
        
        # Header
        with ui.element('div').style(
            'padding: 18px 20px; border-bottom: 1px solid #e2e8f0; '
            'display: flex; align-items: center; justify-content: space-between; '
            'width: 100%; box-sizing: border-box;'
        ):
            with ui.element('div').style('display: flex; align-items: center; gap: 12px;'):
                with ui.element('div').style(
                    'width: 34px; height: 34px; background: #f1f5f9; border-radius: 8px; '
                    'display: flex; align-items: center; justify-content: center;'
                ):
                    ui.icon('settings', size='18px').style('color: #64748b;')
                ui.label('Settings').style(
                    'font-size: 0.95rem; font-weight: 600; color: #1e293b;'
                )
            
            ui.button(icon='close', on_click=dialog.close).props(
                'flat round dense'
            ).style('color: #94a3b8;')
        
        # Settings sections
        with ui.element('div').style(
            'padding: 16px 20px; width: 100%; box-sizing: border-box;'
        ):
            # Performance
            _settings_section('speed', 'Performance', [
                ('Max parallel workers', 'Number of CPU cores for batch processing'),
                ('Auto-cleanup old analyses', 'Keep last N results per session'),
            ])
            
            # Data & Storage
            _settings_section('folder', 'Data & Storage', [
                ('Data directory', 'Location for databases and analysis files'),
                ('Database backup / restore', 'One-click backup of all session data'),
                ('Clear cache', 'Remove temporary files and window cache'),
            ])
            
            # Export
            _settings_section('download', 'Export Defaults', [
                ('Decimal places', 'Precision for exported Excel values'),
                ('Default export folder', 'Where to save exported files'),
            ])
            
            # Display
            _settings_section('palette', 'Display', [
                ('Grid color thresholds', 'Customize wall thickness color bands'),
                ('Number format', 'Decimal separator and grouping'),
            ])
            
            # Updates
            _settings_section('system_update', 'Updates', [
                ('Check on startup', 'Automatically check for new versions'),
                ('Update server path', 'Shared drive location for updates'),
            ])
        
        # Footer
        with ui.element('div').style(
            'padding: 14px 20px; border-top: 1px solid #e2e8f0; '
            'display: flex; align-items: center; justify-content: center; gap: 8px; '
            'width: 100%; box-sizing: border-box; background: #f8fafc;'
        ):
            ui.icon('construction', size='16px').style('color: #94a3b8;')
            ui.label('Settings will be available in a future update').style(
                'font-size: 0.75rem; color: #94a3b8;'
            )
    
    dialog.open()


def _settings_section(icon_name, title, items):
    with ui.element('div').style('margin-bottom: 16px;'):
        # Section header
        with ui.element('div').style(
            'display: flex; align-items: center; gap: 8px; margin-bottom: 8px;'
        ):
            ui.icon(icon_name, size='16px').style('color: #94a3b8;')
            ui.label(title).style(
                'font-size: 0.8rem; font-weight: 600; color: #64748b; '
                'text-transform: uppercase; letter-spacing: 0.03em;'
            )
        
        # Items
        with ui.element('div').style(
            'border: 1px solid #e2e8f0; border-radius: 8px; overflow: hidden;'
        ):
            for i, (name, desc) in enumerate(items):
                border_top = 'border-top: 1px solid #f1f5f9;' if i > 0 else ''
                with ui.element('div').style(
                    f'display: flex; align-items: center; justify-content: space-between; '
                    f'padding: 10px 14px; {border_top} opacity: 0.5;'
                ):
                    with ui.column().classes('gap-0'):
                        ui.label(name).style(
                            'font-size: 0.825rem; font-weight: 500; color: #1e293b;'
                        )
                        ui.label(desc).style(
                            'font-size: 0.7rem; color: #94a3b8;'
                        )
                    ui.icon('lock', size='14px').style('color: #cbd5e1;')


















