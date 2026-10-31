# backend/__init__.py
"""
Tower's application layer: everything the app does, with no UI (ADR 0007).

Calls the engine; never imports the app (app/), a UI library or the web
framework. tests/test_boundaries.py enforces this.
"""
