# engine/__init__.py
"""
Tower calculation engine: corrosion and fatigue assessment as pure calculation.

The engine never imports from the app — no screens, database or files
(ADR 0002). The app calls the engine; tests/test_boundaries.py enforces
the direction.
"""

# Stored with every assessment (ADR 0003). Bump it in the same commit as any
# deliberate change to engine results (the ones with a CHANGELOG entry).
ENGINE_VERSION = '2.0.0'
