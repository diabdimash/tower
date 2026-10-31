# app/screens/batch/state.py
class BatchScreenState:
    """Centralized state management for batch screen."""
    
    def __init__(self):
        self.batch_id = None
        self.selected_items = set()
        self.view_mode = 'inputs'
        self.last_refresh = None
        self.table_ref = None
        self.selection_epoch = 0
        
    def reset(self, batch_id=None):
        """Reset state for new batch."""
        self.batch_id = batch_id
        self.selected_items.clear()
        self.view_mode = 'inputs'
        self.last_refresh = None
        self.selection_epoch = 0
        
    def toggle_selection(self, item_id):
        """Toggle item selection."""
        if item_id in self.selected_items:
            self.selected_items.remove(item_id)
        else:
            self.selected_items.add(item_id)
        
        self.selection_epoch += 1
        
        return item_id in self.selected_items