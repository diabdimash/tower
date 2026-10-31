# A functional core with a thin, typed application layer — not full domain-driven design

The engine stays a set of pure functions over data (the functional core). Around it, `backend/` is a thin application layer: `domain/` holds immutable, validated Pydantic models named after `CONTEXT.md` (Scan, AssessmentInputs, ReadingLimits, Assessment, WindowSummary, Fingerprint) and does no I/O; `services/` has one module per use case that loads, calls the engine and saves; `store/` is plain SQL over SQLite plus parquet files, with numbered migrations; `jobs/` runs long work; one `wiring.py` builds it all from a data folder. Dependencies point inward only — frontend → api → backend → engine — and boundary tests enforce each step. Tower is one user on one offline machine whose difficulty is in the formulas, not in business rules spread across many entities, so aggregates, domain events, CQRS and event sourcing would add indirection without solving a problem it has. What it does take from domain-driven design is the shared vocabulary and typed models in place of v1's untyped inputs dictionary, whose silently mismatched keys caused bugs such as the batch/calc Von Mises pressure mismatch fixed in 1.0.6.

## Considered Options

- **Full domain-driven design (rich aggregates, repositories for everything, domain events)** — rejected: built for concurrent, rule-heavy business systems; here it would wrap pure formulas in behaviour-bearing objects and make bit-for-bit regression harder.
- **Keep v1's shape (services passing dicts, screens holding logic)** — rejected: the source of the single/batch disagreements M2 fixed.
- **An ORM (SQLAlchemy)** — rejected for now: a small schema is clearer as explicit SQL.

## Consequences

- The engine's own interface is unchanged (it is pinned by the regression baseline); services convert typed models to what the engine expects at the boundary.
- The domain models are the source for the API's generated TypeScript types (ADR 0005).
- No dependency-injection framework, plugin registry or event bus; `wiring.py` is the only place objects are assembled.
- Services are tested against a real SQLite database in a temporary folder, not mocks.
