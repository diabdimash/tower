# app/styles/theme.py
from nicegui import ui

def install_theme():
    ui.add_head_html("""
    <style>
      :root{
        --brand:#2563eb;            /* primary blue */
        --brand-weak:#93c5fd;
        --text-weak:#6b7280;
        --chip-bg:#f3f4f6;
      }

      /* Header */
      .app-header{
        background: var(--brand);
        color: #fff;
        border-bottom: 1px solid rgba(255,255,255,.12);
      }
      .app-logo{ letter-spacing:.4px; color:#fff; }

      /* Make buttons (tabs) readable on blue header */
      .tab.q-btn--unelevated{
        background-color: rgba(255,255,255,.18) !important;
        color: #fff !important;
        border: 1px solid rgba(255,255,255,.28);
        border-radius: 9999px;
        padding: 6px 12px;
        transition: background-color .15s ease;
      }
      .tab.q-btn--unelevated:hover{
        background-color: rgba(255,255,255,.28) !important;
      }
      .tab-active.q-btn--unelevated{
        background-color: #fff !important;
        color: var(--brand) !important;
        border-color: #fff;
        box-shadow: 0 2px 8px rgba(37,99,235,.25);
      }

      /* General polish */
      .kpi { border-radius: 12px; padding: 10px 12px; background:#fafafa; border:1px solid #eee; }
      .blue-input input, .blue-input .q-field__native { color:#1d4ed8 !important; }
      .sticky-toolbar { position: sticky; top: 64px; z-index: 5; background: white; border-bottom: 1px solid #eee; }
      .toolbar { padding: 8px 12px; }
    </style>
    """)
