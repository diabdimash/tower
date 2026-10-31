# app/screens/batch/components/filter_bar.py
from nicegui import ui
from dataclasses import dataclass, field
from typing import List, Dict, Callable, Optional


@dataclass
class FilterDef:
    """Definition of a single filter."""
    key: str
    label: str
    type: str  # 'search', 'select', 'threshold'
    options: List[str] = field(default_factory=list)
    default: any = None
    width: str = '130px'
    placeholder: str = ''
    
    def matches(self, row: dict, value) -> bool:
        raise NotImplementedError


class SearchFilter(FilterDef):
    """Free text search across specified fields."""
    
    def __init__(self, fields: List[str] = None, width: str = '200px'):
        super().__init__(
            key='search',
            label='Search',
            type='search',
            default='',
            width=width,
            placeholder='Search files...'
        )
        self.fields = fields or ['filename']
    
    def matches(self, row: dict, value) -> bool:
        if not value:
            return True
        term = str(value).lower()
        return any(term in str(row.get(f, '')).lower() for f in self.fields)


class SelectFilter(FilterDef):
    """Dropdown filter matching a row field."""
    
    def __init__(self, key: str, label: str, options: List[str],
                 row_field: str = None, width: str = '130px',
                 custom_match: Callable = None):
        super().__init__(
            key=key,
            label=label,
            type='select',
            options=['All'] + options,
            default='All',
            width=width
        )
        self.row_field = row_field or key
        self.custom_match = custom_match
    
    def matches(self, row: dict, value) -> bool:
        if not value or value == 'All':
            return True
        if self.custom_match:
            return self.custom_match(row, value)
        return row.get(self.row_field) == value


class ThresholdFilter(FilterDef):
    """Numeric threshold filter (show rows below/above value)."""
    
    def __init__(self, key: str, label: str, row_field: str,
                 mode: str = 'below', width: str = '130px'):
        super().__init__(
            key=key,
            label=label,
            type='threshold',
            default=None,
            width=width,
            placeholder=f'Max {label}'
        )
        self.row_field = row_field
        self.mode = mode
    
    def matches(self, row: dict, value) -> bool:
        if value is None:
            return True
        row_val = row.get(self.row_field)
        if row_val is None or row_val == '-':
            return True
        try:
            num = float(row_val)
            if self.mode == 'below':
                return num <= float(value)
            return num >= float(value)
        except (ValueError, TypeError):
            return True

class RangeFilter(FilterDef):
    """Range filter with min-max displayed as a single compact unit."""
    
    def __init__(self, key: str, label: str, row_field: str, 
                 unit: str = '', width: str = '220px'):
        super().__init__(
            key=key,
            label=label,
            type='range',
            default={'min': None, 'max': None},
            width=width,
        )
        self.row_field = row_field
        self.unit = unit
    
    def matches(self, row: dict, value) -> bool:
        if not value or (value.get('min') is None and value.get('max') is None):
            return True
        row_val = row.get(self.row_field)
        if row_val is None or row_val == '-':
            return True
        try:
            num = float(row_val)
            if value.get('min') is not None and num < float(value['min']):
                return False
            if value.get('max') is not None and num > float(value['max']):
                return False
            return True
        except (ValueError, TypeError):
            return True

class FilterBar:
    """Reusable filter bar for batch tables.
    
    Designed for lightweight in-place table updates.
    on_change callback should update table.rows directly,
    NOT rebuild the entire table DOM.
    """
    
    def __init__(self, filters: List[FilterDef], on_change: Callable):
        self.filters = {f.key: f for f in filters}
        self.values = {f.key: f.default for f in filters}
        self.on_change = on_change
        self._unfiltered_count = 0
        self._debounce_task = None
    
    @property
    def active_count(self) -> int:
        count = 0
        for f in self.filters.values():
            val = self.values[f.key]
            if f.type == 'search' and val:
                count += 1
            elif f.type == 'select' and val != 'All':
                count += 1
            elif f.type == 'threshold' and val is not None:
                count += 1
            elif f.type == 'range' and val and (val.get('min') is not None or val.get('max') is not None):
                count += 1
        return count
    
    def apply(self, rows: List[dict]) -> List[dict]:
        self._unfiltered_count = len(rows)
        filtered = rows
        for f in self.filters.values():
            val = self.values[f.key]
            filtered = [r for r in filtered if f.matches(r, val)]
        return filtered
    
    # def render_inputs(self):
    #     """Render just the filter input widgets."""
    #     for f in self.filters.values():
    #         if f.type == 'search':
    #             self._render_search(f)
    #         elif f.type == 'select':
    #             self._render_select(f)
    #         elif f.type == 'threshold':
    #             self._render_threshold(f)

    def render_inputs(self):
        """Render just the filter input widgets."""
        # Add CSS for borderless number inputs inside range
        ui.add_head_html('''<style>
        .no-border-input .q-field__control { padding: 0 4px !important; }
        .no-border-input .q-field__control::before { border: none !important; }
        .no-border-input .q-field__control::after { border: none !important; }
        .no-border-input .q-field__native { text-align: center; padding: 0 !important; }
        .no-border-input .q-field__native::placeholder { color: #cbd5e1; font-size: 11px; }
        </style>''')
        
        for f in self.filters.values():
            if f.type == 'search':
                self._render_search(f)
            elif f.type == 'select':
                self._render_select(f)
            elif f.type == 'threshold':
                self._render_threshold(f)
            elif f.type == 'range':
                self._render_range(f)
    
    def clear_all(self):
        """Reset and notify."""
        self.clear_all_values()
        self.on_change()
    
    # def _render_search(self, f: FilterDef):
    #     def on_change(e):
    #         self.values[f.key] = e.value or ''
    #         self._debounced_change()
        
    #     ui.input(
    #         placeholder=f.placeholder,
    #         value=self.values[f.key],
    #         on_change=on_change,
    #     ).props('outlined dense clearable').style(f'width: {f.width};')

    def _render_search(self, f: FilterDef):
        def on_change(e):
            self.values[f.key] = e.value or ''
            self._debounced_change()
        
        ui.input(
            placeholder=f.placeholder,
            value=self.values[f.key],
            on_change=on_change,
        ).props('outlined dense clearable').style(
            f'width: {f.width}; --q-field-border-color: #e2e8f0;'
        )
    
    # def _render_select(self, f: FilterDef):
    #     def on_change(e):
    #         self.values[f.key] = e.value if e.value else 'All'
    #         self.on_change()
        
    #     ui.select(
    #         f.options,
    #         value=self.values[f.key],
    #         label=f.label,
    #         on_change=on_change,
    #     ).props('outlined dense').style(f'width: {f.width};')

    def _render_select(self, f: FilterDef):
        def on_change(e):
            self.values[f.key] = e.value if e.value else 'All'
            self.on_change()
        
        ui.select(
            f.options,
            value=self.values[f.key],
            label=f.label,
            on_change=on_change,
        ).props('outlined dense').style(
            f'width: {f.width}; --q-field-border-color: #e2e8f0;'
        )
    
    def _render_threshold(self, f: FilterDef):
        def on_change(e):
            self.values[f.key] = e.value
            self._debounced_change()
        
        ui.number(
            label=f.label,
            value=self.values[f.key],
            placeholder=f.placeholder,
            on_change=on_change,
        ).props('outlined dense clearable').style(f'width: {f.width};')
    
    # def _render_range(self, f: FilterDef):
    #     val = self.values[f.key] or {'min': None, 'max': None}
        
    #     with ui.element('div').style(
    #         f'width: {f.width}; display: inline-flex; align-items: center; '
    #         'border: 1px solid #e2e8f0; border-radius: 6px; padding: 0; '
    #         'background: white; overflow: hidden; height: 34px;'
    #     ):
    #         # Label
    #         ui.label(f.label).style(
    #             'font-size: 10px; color: #64748b; font-weight: 600; '
    #             'padding: 0 8px; white-space: nowrap; background: #f8fafc; '
    #             'height: 100%; display: flex; align-items: center; '
    #             'border-right: 1px solid #e2e8f0;'
    #         )
            
    #         # Min input
    #         def on_min(e):
    #             current = self.values[f.key] or {'min': None, 'max': None}
    #             current['min'] = e.value
    #             self.values[f.key] = current
    #             self._debounced_change()
            
    #         ui.number(
    #             value=val.get('min'),
    #             placeholder='min',
    #             on_change=on_min,
    #         ).props('borderless dense').style(
    #             'width: 60px; font-size: 12px;'
    #         ).classes('no-border-input')
            
    #         # Separator
    #         ui.label('–').style(
    #             'color: #cbd5e1; font-size: 12px; padding: 0 2px; flex-shrink: 0;'
    #         )
            
    #         # Max input
    #         def on_max(e):
    #             current = self.values[f.key] or {'min': None, 'max': None}
    #             current['max'] = e.value
    #             self.values[f.key] = current
    #             self._debounced_change()
            
    #         ui.number(
    #             value=val.get('max'),
    #             placeholder='max',
    #             on_change=on_max,
    #         ).props('borderless dense').style(
    #             'width: 60px; font-size: 12px;'
    #         ).classes('no-border-input')
            
    #         # Unit
    #         if f.unit:
    #             ui.label(f.unit).style(
    #                 'font-size: 9px; color: #94a3b8; padding: 0 6px 0 0; '
    #                 'white-space: nowrap; flex-shrink: 0;'
    #             )

    def _render_range(self, f: FilterDef):
        val = self.values[f.key] or {'min': None, 'max': None}
        
        with ui.element('div').style(
            f'width: {f.width}; display: inline-flex; align-items: center; '
            'border: 1px solid #c0bfbc; border-radius: 4px; '
            'background: white; overflow: hidden; height: 40px;'
        ):
            # Label
            ui.label(f.label).style(
                'font-size: 11px; color: #64748b; font-weight: 500; '
                'padding: 0 10px; white-space: nowrap; background: #f8fafc; '
                'height: 100%; display: flex; align-items: center; '
                'border-right: 1px solid #e2e8f0;'
            )
            
            # Min input
            def on_min(e):
                current = self.values[f.key] or {'min': None, 'max': None}
                current['min'] = e.value
                self.values[f.key] = current
                self._debounced_change()
            
            ui.number(
                value=val.get('min'),
                placeholder='min',
                on_change=on_min,
            ).props('borderless dense').style(
                'width: 55px; font-size: 12px;'
            ).classes('no-border-input')
            
            # Separator
            ui.label('–').style(
                'color: #94a3b8; font-size: 13px; padding: 0 1px; flex-shrink: 0;'
            )
            
            # Max input
            def on_max(e):
                current = self.values[f.key] or {'min': None, 'max': None}
                current['max'] = e.value
                self.values[f.key] = current
                self._debounced_change()
            
            ui.number(
                value=val.get('max'),
                placeholder='max',
                on_change=on_max,
            ).props('borderless dense').style(
                'width: 55px; font-size: 12px;'
            ).classes('no-border-input')
            
            # Unit
            if f.unit:
                ui.label(f.unit).style(
                    'font-size: 10px; color: #94a3b8; padding: 0 8px 0 2px; '
                    'white-space: nowrap; flex-shrink: 0;'
                )

    def _debounced_change(self):
        import asyncio
        if self._debounce_task and not self._debounce_task.done():
            self._debounce_task.cancel()
        self._debounce_task = asyncio.create_task(self._run_debounced())
    
    async def _run_debounced(self):
        import asyncio
        try:
            await asyncio.sleep(0.3)
            self.on_change()
        except asyncio.CancelledError:
            pass
        
    # def clear_all_values(self):
    #     """Reset values only, no callback."""
    #     for f in self.filters.values():
    #         self.values[f.key] = f.default

    def clear_all_values(self):
        """Reset values only, no callback."""
        for f in self.filters.values():
            if f.type == 'range':
                self.values[f.key] = {'min': None, 'max': None}
            else:
                self.values[f.key] = f.default