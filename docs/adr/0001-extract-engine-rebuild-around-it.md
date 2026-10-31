# Extract the calculation engine, rebuild the app around it

v2 neither rewrites from scratch nor only refactors in place. The corrosion and fatigue calculation code is extracted into its own package, unchanged in behaviour and pinned by tests that compare it against v1 outputs; the application layer (sessions, batches, storage) and the screens are then rebuilt on top of it one feature at a time. The engine is small and is the part that was validated against the VBA and MATLAB originals, so rewriting it would throw that validation away; the problems v2 targets — maintainability, memory, performance, reliability — live mostly outside it.

## Considered Options

- **Big-bang rewrite** — rejected: months of two diverging apps with no definition of "the right numbers" to check the new one against.
- **Pure in-place refactor** — rejected: the current structure (calculations inside screens, separate single and batch paths) would constrain every step.
