# engine/__init__.py
"""
Tower calculation engine: corrosion and fatigue assessment as pure calculation.

The engine never imports from the app — no screens, database or files
(ADR 0002). The app calls the engine; tests/test_engine_boundary.py enforces
the direction.
"""
