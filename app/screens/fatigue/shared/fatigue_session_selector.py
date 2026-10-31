# # app/screens/session_selector.py
# from nicegui import ui
# from datetime import datetime, timedelta

# def session_selector(ctx):
#     """Session selector with modern design."""
    
#     # Custom styles with responsive design
#     ui.add_head_html('''
#     <style>
#     .session-card {
#         background: white;
#         border-radius: 12px;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid #e5e7eb;
#         min-height: 80px;
#         width: 100%;
#     }
#     .session-card:hover {
#         transform: translateY(-2px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.2);
#     }
#     .content-container {
#         max-width: 2600px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     .stat-card {
#         background: white;
#         border-radius: 12px;
#         padding: 1.5rem;
#         border: 1px solid #e5e7eb;
#         min-height: 100px;
#     }
#     .stats-grid {
#         display: grid;
#         grid-template-columns: repeat(4, 1fr);
#         gap: 1rem;
#     }
#     .filter-active {
#         background-color: #4f46e5 !important;
#         color: white !important;
#     }
#     # @media (max-width: 768px) {
#     #     .content-container {
#     #         padding: 0 1rem;
#     #     }
#     #     .session-card {
#     #         min-height: auto;
#     #     }
#     #     .hide-mobile {
#     #         display: none;
#     #     }
#     # }
#     # @media (max-width: 1024px) {
#     #     .stats-grid {
#     #         grid-template-columns: repeat(2, 1fr);
#     #     }
#     # }
#     </style>
#     ''')
    
#     # State management
#     filter_state = {'current': 'All', 'search': ''}
    
#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('content-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('folder_open').classes('text-2xl text-indigo-600 hide-mobile')
#                 ui.label('Analysis Sessions').classes('text-xl font-bold text-gray-900')
            
#             def create_new_session():
#                 session_id = ctx.session_service.create_session(
#                     session_type='single',
#                     name=f'Analysis {datetime.now().strftime("%H:%M")}'
#                 )
#                 ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
            
#             ui.button('New Session', icon='add_circle', 
#                 on_click=create_new_session
#             ).props('unelevated').classes('bg-indigo-600')
    
#     # Main content - full width gray background
#     with ui.column().classes('w-full min-h-screen bg-gray-50 py-6'):
        
#         # Stats bar with responsive grid
#         with ui.element('div').classes('content-container mb-6'):
#             with ui.element('div').classes('stats-grid'):
#                 sessions = ctx.session_service.get_recent(limit=100)
                
#                 stats = [
#                     ('Total Sessions', len(sessions), 'folder', 'text-blue-600'),
#                     ('With Results', len([s for s in sessions if s.get('current_results')]), 'check_circle', 'text-green-600'),
#                     ('From Batch', len([s for s in sessions if s.get('source_batch_item_id')]), 'batch_prediction', 'text-purple-600'),
#                     ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule', 'text-orange-600')
#                 ]
                
#                 for label, count, icon, color in stats:
#                     with ui.element('div').classes('stat-card'):
#                         with ui.row().classes('items-center justify-between h-full'):
#                             with ui.column().classes('gap-1'):
#                                 ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                 ui.label(label).classes('text-sm text-gray-600')
#                             ui.icon(icon).classes(f'text-3xl {color} opacity-80')
        
#         # Filter and Search Bar
#         with ui.element('div').classes('content-container mb-6'):
#             with ui.card().classes('w-full p-4'):
#                 with ui.row().classes('items-center justify-between gap-4 flex-wrap'):
#                     # Filter buttons
#                     filter_row = ui.row().classes('gap-2 items-center flex-wrap')
                    
#                     # Search
#                     search_input = ui.input(placeholder='Search sessions...').props('outlined dense').classes('min-w-[200px]')
#                     search_input.props('prepend-icon=search')
        
#         # Sessions container
#         with ui.element('div').classes('content-container'):
#             session_container = ui.column().classes('w-full gap-3')
        
#         # Filter functions
#         def update_filter(option):
#             filter_state['current'] = option
#             refresh_filter_buttons()
#             refresh_sessions()
        
#         def refresh_filter_buttons():
#             filter_row.clear()
#             with filter_row:
#                 ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                
#                 for option in ['All', 'Regular', 'From Batch', 'With Results']:
#                     btn = ui.button(option).props('flat')
#                     if filter_state['current'] == option:
#                         btn.classes('filter-active')
#                     else:
#                         btn.classes('bg-gray-100')
#                     btn.on('click', lambda o=option: update_filter(o))
        
#         search_input.on('change', lambda: [
#             filter_state.update({'search': search_input.value}),
#             refresh_sessions()
#         ])
        
#         def refresh_sessions():
#             session_container.clear()
            
#             # Get and filter sessions
#             all_sessions = ctx.session_service.get_recent(limit=100)
#             filtered = all_sessions
            
#             if filter_state['current'] == 'Regular':
#                 filtered = [s for s in filtered if not s.get('source_batch_item_id')]
#             elif filter_state['current'] == 'From Batch':
#                 filtered = [s for s in filtered if s.get('source_batch_item_id')]
#             elif filter_state['current'] == 'With Results':
#                 filtered = [s for s in filtered if s.get('current_results')]
            
#             # Search filter
#             if filter_state['search']:
#                 search_term = filter_state['search'].lower()
#                 filtered = [s for s in filtered if search_term in s.get('name', '').lower()]
            
#             with session_container:
#                 if not filtered:
#                     # Empty state
#                     with ui.column().classes('items-center py-12'):
#                         ui.icon('inbox').classes('text-6xl text-gray-300 mb-4')
#                         ui.label('No sessions found').classes('text-xl text-gray-500 mb-2')
#                         ui.label('Try adjusting your filters or create a new session').classes('text-sm text-gray-400')
#                         ui.button('Create New Session', icon='add', on_click=create_new_session).props('flat').classes('text-indigo-600 mt-4')
#                 else:
#                     # Group by date
#                     grouped = {}
#                     for session in filtered:
#                         created = datetime.fromisoformat(session['created_at'])
#                         date_key = created.strftime('%Y-%m-%d')
#                         if date_key not in grouped:
#                             grouped[date_key] = []
#                         grouped[date_key].append(session)
                    
#                     for date_str, day_sessions in sorted(grouped.items(), reverse=True):
#                         # Date label
#                         date_obj = datetime.strptime(date_str, '%Y-%m-%d')
#                         today = datetime.now().date()
                        
#                         if date_obj.date() == today:
#                             date_label = 'Today'
#                         elif date_obj.date() == (today - timedelta(days=1)):
#                             date_label = 'Yesterday'
#                         else:
#                             date_label = date_obj.strftime('%B %d')
                        
#                         ui.label(date_label).classes('text-sm font-semibold text-gray-600 mb-2 mt-3')
                        
#                         for session in sorted(day_sessions, key=lambda x: x['created_at'], reverse=True):
#                             create_session_card(ctx, session)
        
#         def create_session_card(ctx, session):
#             """Create a clean, responsive session card."""
#             batch_info = None
#             if session.get('source_batch_item_id'):
#                 batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
            
#             with ui.element('div').classes('session-card p-4'):
#                 with ui.row().classes('items-center gap-3 w-full'):
#                     # Status icon
#                     if session.get('current_results'):
#                         ui.icon('check_circle').classes('text-2xl text-green-500 flex-shrink-0')
#                     else:
#                         ui.icon('circle').classes('text-2xl text-gray-400 flex-shrink-0')
                    
#                     # Session info - takes available space
#                     with ui.column().classes('flex-grow min-w-0'):
#                         # Name and batch badge
#                         with ui.row().classes('items-center gap-2 flex-wrap'):
#                             ui.label(session['name']).classes('text-base font-semibold text-gray-900')
#                             if batch_info:
#                                 ui.chip(f'Batch: {batch_info["batch_name"]}').props('outline color=purple size=sm')
                        
#                         # Metadata in one line
#                         with ui.row().classes('items-center gap-3 text-sm text-gray-600 mt-1 flex-wrap'):
#                             # Grid
#                             grid_text = 'No grid'
#                             if session.get('dataset_id'):
#                                 try:
#                                     dataset = ctx.datasets.get(session['dataset_id'])
#                                     if dataset and hasattr(dataset, 'df'):
#                                         rows, cols = dataset.df.shape
#                                         grid_text = f'{rows}×{cols} grid'
#                                 except:
#                                     pass
                            
#                             with ui.row().classes('items-center gap-1'):
#                                 ui.icon('grid_on').classes('text-xs')
#                                 ui.label(grid_text)
                            
#                             # File
#                             file_text = 'No file'
#                             if session.get('dataset_id'):
#                                 try:
#                                     dataset = ctx.datasets.get(session['dataset_id'])
#                                     if dataset and dataset.source_filename:
#                                         # Truncate filename for mobile
#                                         file_text = dataset.source_filename
#                                         if len(file_text) > 20:
#                                             file_text = file_text[:20] + '...'
#                                 except:
#                                     pass
                            
#                             with ui.row().classes('items-center gap-1 hide-mobile'):
#                                 ui.icon('insert_drive_file').classes('text-xs')
#                                 ui.label(file_text)
                            
#                             # Time
#                             created = datetime.fromisoformat(session['created_at'])
#                             with ui.row().classes('items-center gap-1'):
#                                 ui.icon('schedule').classes('text-xs')
#                                 ui.label(created.strftime('%H:%M'))
                            
#                             # Calculated status
#                             if session.get('current_results'):
#                                 ui.label('• Calculated').classes('text-green-600 font-medium')
                    
#                     # Actions - fixed width
#                     with ui.row().classes('gap-1 flex-shrink-0'):
#                         if batch_info and batch_info.get('batch_id'):
#                             ui.button(icon='batch_prediction').props('flat dense round').tooltip('Back to Batch').on(
#                                 'click', lambda bid=batch_info['batch_id']: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                             )
                        
#                         ui.button(icon='visibility').props('flat dense round').tooltip('View').on(
#                             'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
#                         )
                        
#                         ui.button(icon='delete').props('flat dense round color=red').tooltip('Delete').on(
#                             'click', lambda s=session: delete_session_confirm(ctx, s)
#                         )
        
#         def delete_session_confirm(ctx, session):
#             """Delete confirmation dialog."""
#             dialog = ui.dialog()
            
#             with dialog, ui.card().classes('w-96'):
#                 ui.label('Delete Session').classes('text-xl font-semibold mb-2')
#                 ui.label(f'Are you sure you want to delete "{session["name"]}"?').classes('text-gray-700 mb-1')
#                 ui.label('This action cannot be undone.').classes('text-sm text-red-600 mb-4')
                
#                 with ui.row().classes('justify-end gap-2'):
#                     ui.button('Cancel', on_click=dialog.close).props('flat')
#                     ui.button('Delete', 
#                         on_click=lambda: [
#                             ctx.session_service.delete_session(session['id']),
#                             ui.notify('Session deleted', type='positive'),
#                             dialog.close(),
#                             refresh_sessions()
#                         ]
#                     ).props('unelevated').classes('bg-red-600')
            
#             dialog.open()
        
#         # Initialize
#         refresh_filter_buttons()
#         refresh_sessions()

# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False


# # app/screens/session_selector.py
# from nicegui import ui
# from datetime import datetime, timedelta

# def session_selector(ctx):
#     """Session selector with modern design."""
    
#     # Custom styles with responsive design
#     ui.add_head_html('''
#     <style>
#     .session-card {
#         background: white;
#         border-radius: 12px;
#         transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
#         border: 1px solid #e5e7eb;
#         min-height: 80px;
#         width: 100%;
#     }
#     .session-card:hover {
#         transform: translateY(-2px);
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
#         border-color: rgba(99, 102, 241, 0.2);
#     }
#     .content-container {
#         max-width: 2600px;
#         margin: 0 auto;
#         padding: 0 1.5rem;
#     }
#     .stat-card {
#         background: white;
#         border-radius: 12px;
#         padding: 1.5rem;
#         border: 1px solid #e5e7eb;
#         min-height: 100px;
#     }
#     .stats-grid {
#         display: grid;
#         grid-template-columns: repeat(4, 1fr);
#         gap: 1rem;
#     }
#     .filter-active {
#         background-color: #4f46e5 !important;
#         color: white !important;
#     }
#     # @media (max-width: 768px) {
#     #     .content-container {
#     #         padding: 0 1rem;
#     #     }
#     #     .session-card {
#     #         min-height: auto;
#     #     }
#     #     .hide-mobile {
#     #         display: none;
#     #     }
#     # }
#     # @media (max-width: 1024px) {
#     #     .stats-grid {
#     #         grid-template-columns: repeat(2, 1fr);
#     #     }
#     # }
#     </style>
#     ''')
    
#     # State management
#     filter_state = {'current': 'All', 'search': '', 'page': 0, 'per_page': 20}
#     sessions_cache = {'data': None, 'stats': None}
    
#     # Header
#     with ui.header().classes('bg-white shadow-sm border-b'):
#         with ui.row().classes('content-container w-full items-center justify-between'):
#             with ui.row().classes('items-center gap-3'):
#                 ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
#                 ui.icon('folder_open').classes('text-2xl text-indigo-600 hide-mobile')
#                 ui.label('Analysis Sessions').classes('text-xl font-bold text-gray-900')
            
#             def create_new_session():
#                 session_id = ctx.session_service.create_session(
#                     session_type='single',
#                     name=f'Analysis {datetime.now().strftime("%H:%M")}'
#                 )
#                 ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
            
#             ui.button('New Session', icon='add_circle', 
#                 on_click=create_new_session
#             ).props('unelevated').classes('bg-indigo-600')
    
#     # Main content - full width gray background
#     with ui.column().classes('w-full min-h-screen bg-gray-50 py-6'):
        
#         # # Stats bar with responsive grid
#         # with ui.element('div').classes('content-container mb-6'):
#         #     with ui.element('div').classes('stats-grid'):
#         #         sessions = ctx.session_service.get_recent(limit=100)
                
#         #         stats = [
#         #             ('Total Sessions', len(sessions), 'folder', 'text-blue-600'),
#         #             ('With Results', len([s for s in sessions if s.get('current_results')]), 'check_circle', 'text-green-600'),
#         #             ('From Batch', len([s for s in sessions if s.get('source_batch_item_id')]), 'batch_prediction', 'text-purple-600'),
#         #             ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule', 'text-orange-600')
#         #         ]
                
#         #         for label, count, icon, color in stats:
#         #             with ui.element('div').classes('stat-card'):
#         #                 with ui.row().classes('items-center justify-between h-full'):
#         #                     with ui.column().classes('gap-1'):
#         #                         ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#         #                         ui.label(label).classes('text-sm text-gray-600')
#         #                     ui.icon(icon).classes(f'text-3xl {color} opacity-80')
#         # Stats bar - calculate once and cache
#         stats_container = ui.element('div').classes('content-container mb-6')
        
#         def load_stats():
#             """Load stats asynchronously."""
#             if not sessions_cache['stats']:
#                 sessions = ctx.session_service.get_recent(limit=100)
#                 sessions_cache['stats'] = {
#                     'total': len(sessions),
#                     'with_results': len([s for s in sessions if s.get('current_results')]),
#                     'from_batch': len([s for s in sessions if s.get('source_batch_item_id')]),
#                     'this_week': len([s for s in sessions if _is_this_week(s)])
#                 }
            
#             with stats_container:
#                 stats_container.clear()
#                 with ui.element('div').classes('stats-grid'):
#                     stats = [
#                         ('Total Sessions', sessions_cache['stats']['total'], 'folder', 'text-blue-600'),
#                         ('With Results', sessions_cache['stats']['with_results'], 'check_circle', 'text-green-600'),
#                         ('From Batch', sessions_cache['stats']['from_batch'], 'batch_prediction', 'text-purple-600'),
#                         ('This Week', sessions_cache['stats']['this_week'], 'schedule', 'text-orange-600')
#                     ]
                    
#                     for label, count, icon, color in stats:
#                         with ui.element('div').classes('stat-card'):
#                             with ui.row().classes('items-center justify-between h-full'):
#                                 with ui.column().classes('gap-1'):
#                                     ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
#                                     ui.label(label).classes('text-sm text-gray-600')
#                                 ui.icon(icon).classes(f'text-3xl {color} opacity-80')
        
#         # Show loading spinner initially
#         with stats_container:
#             ui.spinner('dots', size='lg', color='indigo').classes('mx-auto my-4')
        
#         # Load stats after page renders
#         ui.timer(0.1, load_stats, once=True)

#         # Filter and Search Bar
#         with ui.element('div').classes('content-container mb-6'):
#             with ui.card().classes('w-full p-4'):
#                 with ui.row().classes('items-center justify-between gap-4 flex-wrap'):
#                     # Filter buttons
#                     filter_row = ui.row().classes('gap-2 items-center flex-wrap')
                    
#                     # Search
#                     search_input = ui.input(placeholder='Search sessions...').props('outlined dense').classes('min-w-[200px]')
#                     search_input.props('prepend-icon=search')
        
#         # Sessions container
#         with ui.element('div').classes('content-container'):
#             session_container = ui.column().classes('w-full gap-3')
#             load_more_container = ui.element('div').classes('w-full')

#         # Filter functions
#         def update_filter(option):
#             filter_state['current'] = option
#             refresh_filter_buttons()
#             refresh_sessions()
        
#         def refresh_filter_buttons():
#             filter_row.clear()
#             with filter_row:
#                 ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                
#                 for option in ['All', 'Regular', 'From Batch', 'With Results']:
#                     btn = ui.button(option).props('flat')
#                     if filter_state['current'] == option:
#                         btn.classes('filter-active')
#                     else:
#                         btn.classes('bg-gray-100')
#                     btn.on('click', lambda o=option: update_filter(o))
        
#         search_input.on('change', lambda: [
#             filter_state.update({'search': search_input.value}),
#             refresh_sessions()
#         ])
        
#         def refresh_sessions(reset_page=True):
#             if reset_page:
#                 filter_state['page'] = 0
            
#             session_container.clear()
#             load_more_container.clear()
            
#             limit = filter_state['per_page']
#             offset = filter_state['page'] * limit

#             # Get and filter sessions
#             all_sessions = ctx.session_service.get_recent(
#                 limit=limit, 
#                 offset=offset
#             )
#             filtered = all_sessions
            
#             if filter_state['current'] == 'Regular':
#                 filtered = [s for s in filtered if not s.get('source_batch_item_id')]
#             elif filter_state['current'] == 'From Batch':
#                 filtered = [s for s in filtered if s.get('source_batch_item_id')]
#             elif filter_state['current'] == 'With Results':
#                 filtered = [s for s in filtered if s.get('current_results')]
            
#             # Search filter
#             if filter_state['search']:
#                 search_term = filter_state['search'].lower()
#                 filtered = [s for s in filtered if search_term in s.get('name', '').lower()]
            
#             with session_container:
#                 if not filtered:
#                     # Empty state
#                     with ui.column().classes('items-center py-12'):
#                         ui.icon('inbox').classes('text-6xl text-gray-300 mb-4')
#                         ui.label('No sessions found').classes('text-xl text-gray-500 mb-2')
#                         ui.label('Try adjusting your filters or create a new session').classes('text-sm text-gray-400')
#                         ui.button('Create New Session', icon='add', on_click=create_new_session).props('flat').classes('text-indigo-600 mt-4')
#                 else:
#                     # Group by date
#                     grouped = {}
#                     for session in filtered:
#                         created = datetime.fromisoformat(session['created_at'])
#                         date_key = created.strftime('%Y-%m-%d')
#                         if date_key not in grouped:
#                             grouped[date_key] = []
#                         grouped[date_key].append(session)
                    
#                     for date_str, day_sessions in sorted(grouped.items(), reverse=True):
#                         # Date label
#                         date_obj = datetime.strptime(date_str, '%Y-%m-%d')
#                         today = datetime.now().date()
                        
#                         if date_obj.date() == today:
#                             date_label = 'Today'
#                         elif date_obj.date() == (today - timedelta(days=1)):
#                             date_label = 'Yesterday'
#                         else:
#                             date_label = date_obj.strftime('%B %d')
                        
#                         ui.label(date_label).classes('text-sm font-semibold text-gray-600 mb-2 mt-3')
                        
#                         for session in sorted(day_sessions, key=lambda x: x['created_at'], reverse=True):
#                             create_session_card(ctx, session)
            
#             if len(filtered) == limit:  # If we got full page, there might be more
#                 with load_more_container:
#                     ui.button('Load More', icon='expand_more').props('flat wide').on(
#                         'click', lambda: [
#                             filter_state.update({'page': filter_state['page'] + 1}),
#                             refresh_sessions(reset_page=False)  # Don't reset page
#                         ]
#                     ).classes('mt-4 w-full')
        
#         def create_session_card(ctx, session):
#             """Create a clean, responsive session card."""
#             batch_info = None
#             if session.get('source_batch_item_id'):
#                 batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
            
#             with ui.element('div').classes('session-card p-4'):
#                 with ui.row().classes('items-center gap-3 w-full'):
#                     # Status icon
#                     if session.get('current_results'):
#                         ui.icon('check_circle').classes('text-2xl text-green-500 flex-shrink-0')
#                     else:
#                         ui.icon('circle').classes('text-2xl text-gray-400 flex-shrink-0')
                    
#                     # Session info - takes available space
#                     with ui.column().classes('flex-grow min-w-0'):
#                         # Name and batch badge
#                         with ui.row().classes('items-center gap-2 flex-wrap'):
#                             ui.label(session['name']).classes('text-base font-semibold text-gray-900')
#                             if batch_info:
#                                 ui.chip(f'Batch: {batch_info["batch_name"]}').props('outline color=purple size=sm')
                        
#                         # Metadata in one line
#                         with ui.row().classes('items-center gap-3 text-sm text-gray-600 mt-1 flex-wrap'):
#                             # Grid
#                             grid_text = 'No grid'
#                             if session.get('dataset_id'):
#                                 try:
#                                     dataset = ctx.datasets.get(session['dataset_id'])
#                                     if dataset and hasattr(dataset, 'df'):
#                                         rows, cols = dataset.df.shape
#                                         grid_text = f'{rows}×{cols} grid'
#                                 except:
#                                     pass
                            
#                             with ui.row().classes('items-center gap-1'):
#                                 ui.icon('grid_on').classes('text-xs')
#                                 ui.label(grid_text)
                            
#                             # File
#                             file_text = 'No file'
#                             if session.get('dataset_id'):
#                                 try:
#                                     dataset = ctx.datasets.get(session['dataset_id'])
#                                     if dataset and dataset.source_filename:
#                                         # Truncate filename for mobile
#                                         file_text = dataset.source_filename
#                                         if len(file_text) > 20:
#                                             file_text = file_text[:20] + '...'
#                                 except:
#                                     pass
                            
#                             with ui.row().classes('items-center gap-1 hide-mobile'):
#                                 ui.icon('insert_drive_file').classes('text-xs')
#                                 ui.label(file_text)
                            
#                             # Time
#                             created = datetime.fromisoformat(session['created_at'])
#                             with ui.row().classes('items-center gap-1'):
#                                 ui.icon('schedule').classes('text-xs')
#                                 ui.label(created.strftime('%H:%M'))
                            
#                             # Calculated status
#                             if session.get('current_results'):
#                                 ui.label('• Calculated').classes('text-green-600 font-medium')
                    
#                     # Actions - fixed width
#                     with ui.row().classes('gap-1 flex-shrink-0'):
#                         if batch_info and batch_info.get('batch_id'):
#                             ui.button(icon='batch_prediction').props('flat dense round').tooltip('Back to Batch').on(
#                                 'click', lambda bid=batch_info['batch_id']: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
#                             )
                        
#                         ui.button(icon='visibility').props('flat dense round').tooltip('View').on(
#                             'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
#                         )
                        
#                         ui.button(icon='delete').props('flat dense round color=red').tooltip('Delete').on(
#                             'click', lambda s=session: delete_session_confirm(ctx, s)
#                         )

#         def create_session_card_optimized(ctx, session):
#             """Lighter version without immediate lookups."""
#             with ui.element('div').classes('session-card p-4'):
#                 with ui.row().classes('items-center gap-3 w-full'):
#                     # Status icon
#                     if session.get('current_results'):
#                         ui.icon('check_circle').classes('text-2xl text-green-500 flex-shrink-0')
#                     else:
#                         ui.icon('circle').classes('text-2xl text-gray-400 flex-shrink-0')
                    
#                     # Session info
#                     with ui.column().classes('flex-grow min-w-0'):
#                         with ui.row().classes('items-center gap-2 flex-wrap'):
#                             ui.label(session['name']).classes('text-base font-semibold text-gray-900')
                            
#                             # Just show badge, don't lookup details
#                             if session.get('source_batch_item_id'):
#                                 ui.chip('From Batch').props('outline color=purple size=sm')
                        
#                         # Basic time only - no dataset lookups
#                         created = datetime.fromisoformat(session['created_at'])
#                         with ui.row().classes('items-center gap-3 text-sm text-gray-600 mt-1'):
#                             ui.icon('schedule').classes('text-xs')
#                             ui.label(created.strftime('%H:%M'))
                            
#                             if session.get('current_results'):
#                                 ui.label('• Calculated').classes('text-green-600 font-medium')
                    
#                     # Actions
#                     with ui.row().classes('gap-1 flex-shrink-0'):
#                         ui.button(icon='visibility').props('flat dense round').on(
#                             'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
#                         )
#                         ui.button(icon='delete').props('flat dense round color=red').on(
#                             'click', lambda s=session: delete_session_confirm(ctx, s)
#                         )
                
#         def delete_session_confirm(ctx, session):
#             """Delete confirmation dialog."""
#             dialog = ui.dialog()
            
#             with dialog, ui.card().classes('w-96'):
#                 ui.label('Delete Session').classes('text-xl font-semibold mb-2')
#                 ui.label(f'Are you sure you want to delete "{session["name"]}"?').classes('text-gray-700 mb-1')
#                 ui.label('This action cannot be undone.').classes('text-sm text-red-600 mb-4')
                
#                 with ui.row().classes('justify-end gap-2'):
#                     ui.button('Cancel', on_click=dialog.close).props('flat')
#                     ui.button('Delete', 
#                         on_click=lambda: [
#                             ctx.session_service.delete_session(session['id']),
#                             ui.notify('Session deleted', type='positive'),
#                             dialog.close(),
#                             refresh_sessions()
#                         ]
#                     ).props('unelevated').classes('bg-red-600')
            
#             dialog.open()
        
#         # Initialize
#         refresh_filter_buttons()
#         refresh_sessions()

# def _is_this_week(session):
#     """Check if session was created this week."""
#     try:
#         created = datetime.fromisoformat(session['created_at'])
#         now = datetime.now()
#         week_start = now - datetime.timedelta(days=now.weekday())
#         return created >= week_start
#     except:
#         return False




# # app/screens/fatigue/shared/session_selector.py
# """Session selector dialog for fatigue analysis - shared between single and batch modes."""

# from typing import Optional, Callable, List, Dict, Any, TYPE_CHECKING, Literal
# from nicegui import ui
# from datetime import datetime

# if TYPE_CHECKING:
#     from app.app_context import AppContext


# class SessionSelector:
#     """
#     Dialog for selecting or creating fatigue sessions.
    
#     Used by both single and batch modes.
#     """
    
#     def __init__(
#         self,
#         ctx: 'AppContext',
#         mode: Literal['single', 'batch'],
#         on_session_selected: Callable[[str], None],
#         on_new_session: Callable[[str], None],
#     ):
#         self.ctx = ctx
#         self.mode = mode
#         self.on_session_selected = on_session_selected
#         self.on_new_session = on_new_session
        
#         self._dialog: Optional[ui.dialog] = None
#         self._sessions_container: Optional[ui.column] = None
#         self._sessions: List[Dict[str, Any]] = []
    
#     def show(self):
#         """Show the session selector dialog."""
#         self._load_sessions()
#         self._build_dialog()
#         self._dialog.open()
    
#     def _load_sessions(self):
#         """Load existing sessions from database."""
#         try:
#             all_sessions = self.ctx.fatigue_service.list_sessions()
#             # Filter by mode - for now, we don't have a type field, 
#             # so we'll show all sessions. You can add filtering later.
#             # TODO: Add session_type to fatigue_sessions table
#             self._sessions = all_sessions
#         except Exception as e:
#             print(f"Error loading sessions: {e}")
#             self._sessions = []
    
#     def _build_dialog(self):
#         """Build the dialog UI."""
#         mode_title = 'Single Analysis' if self.mode == 'single' else 'Batch Analysis'
        
#         with ui.dialog() as self._dialog, ui.card().classes('w-[500px] max-h-[600px]'):
#             # Prevent closing by clicking outside
#             self._dialog.props('persistent')
            
#             # Header
#             with ui.row().classes('w-full items-center mb-4'):
#                 ui.icon('engineering', size='md', color='primary')
#                 ui.label(f'Fatigue {mode_title}').classes('text-xl font-bold flex-grow')
#                 ui.button(icon='close', on_click=lambda: self._go_back()).props('flat round dense')
            
#             # New session section
#             with ui.card().classes('w-full bg-blue-50 mb-4'):
#                 ui.label('Create New Session').classes('font-medium')
#                 with ui.row().classes('w-full items-end gap-2'):
#                     self._name_input = ui.input(
#                         label='Session Name',
#                         placeholder='Enter session name...',
#                         value=f"Fatigue {mode_title} {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#                     ).classes('flex-grow')
#                     ui.button(
#                         'Create',
#                         icon='add',
#                         on_click=self._create_new_session,
#                         color='primary'
#                     )
            
#             # Existing sessions section
#             ui.label('Or Open Existing Session').classes('font-medium mb-2')
            
#             if not self._sessions:
#                 with ui.row().classes('w-full justify-center p-4'):
#                     ui.icon('inbox', size='xl', color='grey')
#                 with ui.row().classes('w-full justify-center'):
#                     ui.label('No existing sessions').classes('text-gray-500 italic')
#             else:
#                 with ui.scroll_area().classes('w-full max-h-64 border rounded'):
#                     with ui.column().classes('w-full gap-0') as self._sessions_container:
#                         for session in self._sessions:
#                             self._build_session_row(session)
    
#     def _build_session_row(self, session):
#         """Build a row for an existing session."""
#         # Handle both FatigueSession objects and dicts
#         if hasattr(session, 'id'):
#             session_id = session.id
#             name = session.name or 'Unnamed'
#             created = session.created_at or ''
#             # These fields may not exist on FatigueSession
#             joints = getattr(session, 'total_joints', 0) or 0
#             completed = getattr(session, 'completed_joints', 0) or 0
#         else:
#             session_id = session['id']
#             name = session.get('name', 'Unnamed')
#             created = session.get('created_at', '')
#             joints = session.get('total_joints', 0)
#             completed = session.get('completed_joints', 0)
        
#         with ui.row().classes('w-full items-center p-2 hover:bg-gray-100 border-b cursor-pointer'):
#             # Main content - clickable area
#             with ui.column().classes('flex-grow gap-0').on('click', lambda s=session_id: self._select_session(s)):
#                 ui.label(name).classes('font-medium')
#                 with ui.row().classes('gap-4 text-xs text-gray-500'):
#                     if created:
#                         ui.label(f"Created: {created[:16]}")
#                     if joints > 0:
#                         ui.label(f"Joints: {completed}/{joints}")
            
#             # Delete button - separate from clickable area
#             delete_btn = ui.button(
#                 icon='delete',
#                 on_click=lambda s=session_id, n=name: self._confirm_delete(s, n)
#             ).props('flat round dense color=negative')
    
#     def _go_back(self):
#         """Go back to dashboard."""
#         self._dialog.close()
#         ui.navigate.to('/')
    
#     def _create_new_session(self):
#         """Create a new session."""
#         name = self._name_input.value.strip()
#         if not name:
#             name = f"Fatigue Analysis {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
#         try:
#             session_id = self.ctx.fatigue_service.create_session(name)
#             self._dialog.close()
#             self.on_new_session(session_id)
#             ui.notify(f'Created session: {name}', type='positive')
#         except Exception as e:
#             ui.notify(f'Failed to create session: {e}', type='negative')
    
#     def _select_session(self, session_id: str):
#         """Select an existing session."""
#         self._dialog.close()
#         self.on_session_selected(session_id)
    
#     def _confirm_delete(self, session_id: str, name: str):
#         """Show delete confirmation."""
#         with ui.dialog() as confirm_dialog, ui.card():
#             ui.label(f'Delete session "{name}"?').classes('text-lg')
#             ui.label('This will delete all joints and results. This cannot be undone.').classes('text-gray-500')
            
#             with ui.row().classes('w-full justify-end gap-2 mt-4'):
#                 ui.button('Cancel', on_click=confirm_dialog.close).props('flat')
                
#                 def do_delete():
#                     try:
#                         self.ctx.fatigue_service.delete_session(session_id)
#                         confirm_dialog.close()
#                         ui.notify(f'Deleted: {name}', type='info')
#                         # Refresh the list
#                         self._refresh_sessions_list()
#                     except Exception as e:
#                         ui.notify(f'Failed to delete: {e}', type='negative')
                
#                 ui.button('Delete', on_click=do_delete, color='negative')
        
#         confirm_dialog.open()
    
#     def _refresh_sessions_list(self):
#         """Refresh the sessions list after delete."""
#         self._load_sessions()
#         if self._sessions_container:
#             self._sessions_container.clear()
#             with self._sessions_container:
#                 if not self._sessions:
#                     with ui.row().classes('w-full justify-center p-4'):
#                         ui.label('No existing sessions').classes('text-gray-500 italic')
#                 else:
#                     for session in self._sessions:
#                         self._build_session_row(session)





# app/screens/fatigue/shared/fatigue_session_selector.py
"""
Fatigue session selector - function interface for routing.

Provides simple function calls for the screen router.
"""

from typing import TYPE_CHECKING, Literal
from nicegui import ui

if TYPE_CHECKING:
    from app.app_context import AppContext

from .session_selector import SessionSelector


def fatigue_session_selector(ctx: 'AppContext', mode: Literal['single', 'batch'] = 'single'):
    """
    Show fatigue session selector dialog.
    
    Used by router for /fatigue and /fatigue/batch routes.
    
    Args:
        ctx: Application context
        mode: 'single' or 'batch'
    """
    
    def on_session_selected(session_id: str):
        """Navigate to session when selected."""
        if mode == 'single':
            ui.navigate.to(f'/fatigue/session/{session_id}')
        else:
            ui.navigate.to(f'/fatigue/batch/{session_id}')
    
    def on_new_session(session_id: str):
        """Navigate to new session."""
        if mode == 'single':
            ui.navigate.to(f'/fatigue/session/{session_id}')
        else:
            ui.navigate.to(f'/fatigue/batch/{session_id}')
    
    # Build a simple page with the selector
    with ui.column().classes('w-full h-screen items-center justify-center'):
        selector = SessionSelector(
            ctx=ctx,
            mode=mode,
            on_session_selected=on_session_selected,
            on_new_session=on_new_session,
        )
        selector.show()


def session_selector(ctx: 'AppContext'):
    """
    Show corrosion session selector (for /corrosion/lml/sessions route).
    
    This is a placeholder - update to use actual corrosion session selector.
    """
    # For now, redirect to dashboard
    # TODO: Implement corrosion session selector
    ui.navigate.to('/')


# Export for backward compatibility
__all__ = [
    'fatigue_session_selector',
    'session_selector',
    'SessionSelector',
]