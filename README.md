# UT App — NiceGUI + AG Grid

## Quick start
```bash
# (optional) create venv
pip install -e .
python -m app.main
# open http://127.0.0.1:8080
```

## What’s inside
- **NiceGUI** UI with screens in `app/screens/`
- **API layer** in `app/api/` (datasets, grid rows, patches)
- **Services** in `app/services/` for dataset store, exporters
- **Reusable components** in `app/components/`
- **Client JS** in `app/public/js/`
- **Dynamic CSS** in `app/styles/`

## Notes
- Server keeps a stable `_rid` for each row.
- Edits send minimal patches (rid, col, value).
- Bands styling is purely client-side CSS (no data change).
