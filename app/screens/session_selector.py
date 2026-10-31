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


# app/screens/session_selector.py
from nicegui import ui
from datetime import datetime, timedelta

def session_selector(ctx):
    """Session selector with modern design."""
    print("FASFADSFADF")
    # Custom styles with responsive design
    ui.add_head_html('''
    <style>
    .session-card {
        background: white;
        border-radius: 12px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid #e5e7eb;
        min-height: 80px;
        width: 100%;
    }
    .session-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        border-color: rgba(99, 102, 241, 0.2);
    }
    .content-container {
        max-width: 2600px;
        margin: 0 auto;
        padding: 0 1.5rem;
    }
    .stat-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #e5e7eb;
        min-height: 100px;
    }
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
    }
    .filter-active {
        background-color: #4f46e5 !important;
        color: white !important;
    }
    # @media (max-width: 768px) {
    #     .content-container {
    #         padding: 0 1rem;
    #     }
    #     .session-card {
    #         min-height: auto;
    #     }
    #     .hide-mobile {
    #         display: none;
    #     }
    # }
    # @media (max-width: 1024px) {
    #     .stats-grid {
    #         grid-template-columns: repeat(2, 1fr);
    #     }
    # }
    </style>
    ''')
    
    # State management
    filter_state = {'current': 'All', 'search': '', 'page': 0, 'per_page': 20}
    sessions_cache = {'data': None, 'stats': None}
    
    def open_import_dialog():
        from app.services.sharing_service import SharingService
        import tempfile
        from pathlib import Path

        async def handle_import(e):
            try:
                content = e.content.read() if hasattr(e.content, 'read') else e.content
                tmp = Path(tempfile.mktemp(suffix='.corr'))
                tmp.write_bytes(content)
                sharing = SharingService(ctx)
                result = sharing.import_package(tmp)
                tmp.unlink(missing_ok=True)
                dialog.close()
                ui.notify(f"Imported: {result['name']}", type='positive')
                if result['type'] == 'session':
                    ui.navigate.to(f'/corrosion/lml/session/{result["session_id"]}/calc')
                elif result['type'] == 'batch':
                    ui.navigate.to(f'/corrosion/lml/batch/{result["batch_id"]}')
            except Exception as ex:
                ui.notify(f'Import failed: {ex}', type='negative')

        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Import Package').classes('text-lg font-semibold mb-3')
            ui.label('Supports sessions and batch packages (.corr)').classes('text-sm text-gray-500 mb-3')
            ui.upload(label='Select .corr file', auto_upload=True,
                on_upload=handle_import, max_files=1).props('accept=".corr,.zip"')
            ui.button('Cancel', on_click=dialog.close).props('flat')
        dialog.open()

    # Header
    with ui.header().classes('bg-white shadow-sm border-b'):
        with ui.row().classes('content-container w-full items-center justify-between'):
            with ui.row().classes('items-center gap-3'):
                ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat round')
                ui.icon('folder_open').classes('text-2xl text-indigo-600 hide-mobile')
                ui.label('Analysis Sessions').classes('text-xl font-bold text-gray-900')
            
            def create_new_session():
                session_id = ctx.session_service.create_session(
                    session_type='single',
                    name=f'Analysis {datetime.now().strftime("%H:%M")}'
                )
                ui.navigate.to(f'/corrosion/lml/session/{session_id}/grid')
            
            # ui.button('New Session', icon='add_circle', 
            #     on_click=create_new_session
            # ).props('unelevated').classes('bg-indigo-600')
            with ui.row().classes('gap-2'):
                ui.button('Import', icon='file_upload',
                    on_click=open_import_dialog).props('outline')
                ui.button('New Session', icon='add_circle', 
                    on_click=create_new_session
                ).props('unelevated').classes('bg-indigo-600')
    
    # Main content - full width gray background
    with ui.column().classes('w-full min-h-screen bg-gray-50 py-6'):
        
        # # Stats bar with responsive grid
        # with ui.element('div').classes('content-container mb-6'):
        #     with ui.element('div').classes('stats-grid'):
        #         sessions = ctx.session_service.get_recent(limit=100)
                
        #         stats = [
        #             ('Total Sessions', len(sessions), 'folder', 'text-blue-600'),
        #             ('With Results', len([s for s in sessions if s.get('current_results')]), 'check_circle', 'text-green-600'),
        #             ('From Batch', len([s for s in sessions if s.get('source_batch_item_id')]), 'batch_prediction', 'text-purple-600'),
        #             ('This Week', len([s for s in sessions if _is_this_week(s)]), 'schedule', 'text-orange-600')
        #         ]
                
        #         for label, count, icon, color in stats:
        #             with ui.element('div').classes('stat-card'):
        #                 with ui.row().classes('items-center justify-between h-full'):
        #                     with ui.column().classes('gap-1'):
        #                         ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
        #                         ui.label(label).classes('text-sm text-gray-600')
        #                     ui.icon(icon).classes(f'text-3xl {color} opacity-80')
        # Stats bar - calculate once and cache
        stats_container = ui.element('div').classes('content-container mb-6')
        
        def load_stats():
            """Load stats asynchronously."""
            if not sessions_cache['stats']:
                sessions = ctx.session_service.get_recent(limit=100)
                sessions_cache['stats'] = {
                    'total': len(sessions),
                    'with_results': len([s for s in sessions if s.get('current_results')]),
                    'from_batch': len([s for s in sessions if s.get('source_batch_item_id')]),
                    'this_week': len([s for s in sessions if _is_this_week(s)])
                }
            
            with stats_container:
                stats_container.clear()
                with ui.element('div').classes('stats-grid'):
                    stats = [
                        ('Total Sessions', sessions_cache['stats']['total'], 'folder', 'text-blue-600'),
                        ('With Results', sessions_cache['stats']['with_results'], 'check_circle', 'text-green-600'),
                        ('From Batch', sessions_cache['stats']['from_batch'], 'batch_prediction', 'text-purple-600'),
                        ('This Week', sessions_cache['stats']['this_week'], 'schedule', 'text-orange-600')
                    ]
                    
                    for label, count, icon, color in stats:
                        with ui.element('div').classes('stat-card'):
                            with ui.row().classes('items-center justify-between h-full'):
                                with ui.column().classes('gap-1'):
                                    ui.label(str(count)).classes('text-2xl font-bold text-gray-900')
                                    ui.label(label).classes('text-sm text-gray-600')
                                ui.icon(icon).classes(f'text-3xl {color} opacity-80')
        
        # Show loading spinner initially
        with stats_container:
            ui.spinner('dots', size='lg', color='indigo').classes('mx-auto my-4')
        
        # Load stats after page renders
        ui.timer(0.1, load_stats, once=True)

        # Filter and Search Bar
        with ui.element('div').classes('content-container mb-6'):
            with ui.card().classes('w-full p-4'):
                with ui.row().classes('items-center justify-between gap-4 flex-wrap'):
                    # Filter buttons
                    filter_row = ui.row().classes('gap-2 items-center flex-wrap')
                    
                    # Search
                    search_input = ui.input(placeholder='Search sessions...').props('outlined dense').classes('min-w-[200px]')
                    search_input.props('prepend-icon=search')
        
        # Sessions container
        with ui.element('div').classes('content-container'):
            session_container = ui.column().classes('w-full gap-3')
            load_more_container = ui.element('div').classes('w-full')

        # Filter functions
        def update_filter(option):
            filter_state['current'] = option
            refresh_filter_buttons()
            refresh_sessions()
        
        def refresh_filter_buttons():
            filter_row.clear()
            with filter_row:
                ui.label('Filter:').classes('text-sm font-medium text-gray-700')
                
                for option in ['All', 'Regular', 'From Batch', 'With Results']:
                    btn = ui.button(option).props('flat')
                    if filter_state['current'] == option:
                        btn.classes('filter-active')
                    else:
                        btn.classes('bg-gray-100')
                    btn.on('click', lambda o=option: update_filter(o))
        
        search_input.on('change', lambda: [
            filter_state.update({'search': search_input.value}),
            refresh_sessions()
        ])
        
        def refresh_sessions(reset_page=True):
            if reset_page:
                filter_state['page'] = 0
            
            session_container.clear()
            load_more_container.clear()
            
            limit = filter_state['per_page']
            offset = filter_state['page'] * limit

            # Get and filter sessions
            all_sessions = ctx.session_service.get_recent(
                limit=limit, 
                offset=offset
            )
            filtered = all_sessions
            
            if filter_state['current'] == 'Regular':
                filtered = [s for s in filtered if not s.get('source_batch_item_id')]
            elif filter_state['current'] == 'From Batch':
                filtered = [s for s in filtered if s.get('source_batch_item_id')]
            elif filter_state['current'] == 'With Results':
                filtered = [s for s in filtered if s.get('current_results')]
            
            # Search filter
            if filter_state['search']:
                search_term = filter_state['search'].lower()
                filtered = [s for s in filtered if search_term in s.get('name', '').lower()]
            
            with session_container:
                if not filtered:
                    # Empty state
                    with ui.column().classes('items-center py-12'):
                        ui.icon('inbox').classes('text-6xl text-gray-300 mb-4')
                        ui.label('No sessions found').classes('text-xl text-gray-500 mb-2')
                        ui.label('Try adjusting your filters or create a new session').classes('text-sm text-gray-400')
                        ui.button('Create New Session', icon='add', on_click=create_new_session).props('flat').classes('text-indigo-600 mt-4')
                else:
                    # Group by date
                    grouped = {}
                    for session in filtered:
                        created = datetime.fromisoformat(session['created_at'])
                        date_key = created.strftime('%Y-%m-%d')
                        if date_key not in grouped:
                            grouped[date_key] = []
                        grouped[date_key].append(session)
                    
                    for date_str, day_sessions in sorted(grouped.items(), reverse=True):
                        # Date label
                        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        today = datetime.now().date()
                        
                        if date_obj.date() == today:
                            date_label = 'Today'
                        elif date_obj.date() == (today - timedelta(days=1)):
                            date_label = 'Yesterday'
                        else:
                            date_label = date_obj.strftime('%B %d')
                        
                        ui.label(date_label).classes('text-sm font-semibold text-gray-600 mb-2 mt-3')
                        
                        for session in sorted(day_sessions, key=lambda x: x['created_at'], reverse=True):
                            create_session_card(ctx, session)
            
            if len(filtered) == limit:  # If we got full page, there might be more
                with load_more_container:
                    ui.button('Load More', icon='expand_more').props('flat wide').on(
                        'click', lambda: [
                            filter_state.update({'page': filter_state['page'] + 1}),
                            refresh_sessions(reset_page=False)  # Don't reset page
                        ]
                    ).classes('mt-4 w-full')
        
        def create_session_card(ctx, session):
            """Create a clean, responsive session card."""
            batch_info = None
            if session.get('source_batch_item_id'):
                batch_info = ctx.session_service.get_batch_info_for_session(session['id'])
            
            with ui.element('div').classes('session-card p-4'):
                with ui.row().classes('items-center gap-3 w-full'):
                    # Status icon
                    if session.get('current_results'):
                        ui.icon('check_circle').classes('text-2xl text-green-500 flex-shrink-0')
                    else:
                        ui.icon('circle').classes('text-2xl text-gray-400 flex-shrink-0')
                    
                    # Session info - takes available space
                    with ui.column().classes('flex-grow min-w-0'):
                        # Name and batch badge
                        with ui.row().classes('items-center gap-2 flex-wrap'):
                            ui.label(session['name']).classes('text-base font-semibold text-gray-900')
                            if batch_info:
                                ui.chip(f'Batch: {batch_info["batch_name"]}').props('outline color=purple size=sm')
                        
                        # Metadata in one line
                        with ui.row().classes('items-center gap-3 text-sm text-gray-600 mt-1 flex-wrap'):
                            # Grid
                            grid_text = 'No grid'
                            if session.get('dataset_id'):
                                try:
                                    dataset = ctx.datasets.get(session['dataset_id'])
                                    if dataset and hasattr(dataset, 'df'):
                                        # column 0 is the Position label, not a measurement
                                        rows, cols = dataset.df.shape
                                        grid_text = f'{rows}×{cols - 1} grid'
                                except:
                                    pass
                            
                            with ui.row().classes('items-center gap-1'):
                                ui.icon('grid_on').classes('text-xs')
                                ui.label(grid_text)
                            
                            # File
                            file_text = 'No file'
                            if session.get('dataset_id'):
                                try:
                                    dataset = ctx.datasets.get(session['dataset_id'])
                                    if dataset and dataset.source_filename:
                                        # Truncate filename for mobile
                                        file_text = dataset.source_filename
                                        if len(file_text) > 20:
                                            file_text = file_text[:20] + '...'
                                except:
                                    pass
                            
                            with ui.row().classes('items-center gap-1 hide-mobile'):
                                ui.icon('insert_drive_file').classes('text-xs')
                                ui.label(file_text)
                            
                            # Time
                            created = datetime.fromisoformat(session['created_at'])
                            with ui.row().classes('items-center gap-1'):
                                ui.icon('schedule').classes('text-xs')
                                ui.label(created.strftime('%H:%M'))
                            
                            # Calculated status
                            if session.get('current_results'):
                                ui.label('• Calculated').classes('text-green-600 font-medium')
                    
                    # Actions - fixed width
                    with ui.row().classes('gap-1 flex-shrink-0'):
                        if batch_info and batch_info.get('batch_id'):
                            ui.button(icon='batch_prediction').props('flat dense round').tooltip('Back to Batch').on(
                                'click', lambda bid=batch_info['batch_id']: ui.navigate.to(f'/corrosion/lml/batch/{bid}')
                            )
                        
                        ui.button(icon='visibility').props('flat dense round').tooltip('View').on(
                            'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
                        )
                        
                        ui.button(icon='delete').props('flat dense round color=red').tooltip('Delete').on(
                            'click', lambda s=session: delete_session_confirm(ctx, s)
                        )

        def create_session_card_optimized(ctx, session):
            """Lighter version without immediate lookups."""
            with ui.element('div').classes('session-card p-4'):
                with ui.row().classes('items-center gap-3 w-full'):
                    # Status icon
                    if session.get('current_results'):
                        ui.icon('check_circle').classes('text-2xl text-green-500 flex-shrink-0')
                    else:
                        ui.icon('circle').classes('text-2xl text-gray-400 flex-shrink-0')
                    
                    # Session info
                    with ui.column().classes('flex-grow min-w-0'):
                        with ui.row().classes('items-center gap-2 flex-wrap'):
                            ui.label(session['name']).classes('text-base font-semibold text-gray-900')
                            
                            # Just show badge, don't lookup details
                            if session.get('source_batch_item_id'):
                                ui.chip('From Batch').props('outline color=purple size=sm')
                        
                        # Basic time only - no dataset lookups
                        created = datetime.fromisoformat(session['created_at'])
                        with ui.row().classes('items-center gap-3 text-sm text-gray-600 mt-1'):
                            ui.icon('schedule').classes('text-xs')
                            ui.label(created.strftime('%H:%M'))
                            
                            if session.get('current_results'):
                                ui.label('• Calculated').classes('text-green-600 font-medium')
                    
                    # Actions
                    with ui.row().classes('gap-1 flex-shrink-0'):
                        ui.button(icon='visibility').props('flat dense round').on(
                            'click', lambda sid=session['id']: ui.navigate.to(f'/corrosion/lml/session/{sid}/calc')
                        )
                        ui.button(icon='delete').props('flat dense round color=red').on(
                            'click', lambda s=session: delete_session_confirm(ctx, s)
                        )
                
        def delete_session_confirm(ctx, session):
            """Delete confirmation dialog."""
            dialog = ui.dialog()
            
            with dialog, ui.card().classes('w-96'):
                ui.label('Delete Session').classes('text-xl font-semibold mb-2')
                ui.label(f'Are you sure you want to delete "{session["name"]}"?').classes('text-gray-700 mb-1')
                ui.label('This action cannot be undone.').classes('text-sm text-red-600 mb-4')
                
                with ui.row().classes('justify-end gap-2'):
                    ui.button('Cancel', on_click=dialog.close).props('flat')
                    ui.button('Delete', 
                        on_click=lambda: [
                            ctx.session_service.delete_session(session['id']),
                            ui.notify('Session deleted', type='positive'),
                            dialog.close(),
                            refresh_sessions()
                        ]
                    ).props('unelevated').classes('bg-red-600')
            
            dialog.open()
        
        # Initialize
        refresh_filter_buttons()
        refresh_sessions()

def _is_this_week(session):
    """Check if session was created this week."""
    try:
        created = datetime.fromisoformat(session['created_at'])
        now = datetime.now()
        week_start = now - datetime.timedelta(days=now.weekday())
        return created >= week_start
    except:
        return False