# React + TypeScript UI over a Python backend, in the same desktop window

v2's screens are rebuilt in React + TypeScript instead of NiceGUI. The Python side — engine and application layer, still Cython-protected — exposes the application's operations as an API and serves the built frontend inside the existing pywebview window, so packaging, the installer and the update channel are unchanged and there is no server or Electron. TypeScript types for the API are generated from the Python definitions so the two halves cannot drift. The target design language (Twenty-class polish), direct control of AG Grid for large scans, and compile-time checking for a UI that will keep growing all favour React; the developer already knows it.

## Consequences

- The UI stays thin: it never computes anything engineering-relevant (ADR 0002).
- Order is engine, then application layer, then UI. The grid editor is the first React screen and the proving case; if it is not clearly better than the NiceGUI version, this decision is revisited before the other screens are built.
- The existing NiceGUI screens are kept running on top of the new application layer until each is replaced.

## Considered Options

- **Keep NiceGUI with a design system on top** — rejected: lower ceiling on layout control and large-table performance, no static checking.
