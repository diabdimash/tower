# React + TypeScript UI over a Python backend, in the same desktop window

v2's screens are rebuilt in React + TypeScript instead of NiceGUI. The Python side — engine and application layer, still Cython-protected — exposes the application's operations as an API and serves the built frontend inside the existing pywebview window, so packaging, the installer and the update channel are unchanged and there is no server or Electron. TypeScript types for the API are generated from the Python definitions so the two halves cannot drift. The target design language (Twenty-class polish), direct control of AG Grid for large scans, and compile-time checking for a UI that will keep growing all favour React; the developer already knows it.

## Consequences

- The UI stays thin: it never computes anything engineering-relevant (ADR 0002).
- Order is engine, then application layer, then UI. The grid editor is the first React screen and the proving case; if it is not clearly better than the NiceGUI version, this decision is revisited before the other screens are built. Confirmed by the M4 proving review (`docs/reviews/m4-proving-review.md`): on the largest scans it opens 3-5x faster, scrolls with no empty rows, saves faster, and no longer loses edits on a failed or conflicting save.
- The existing NiceGUI screens stay on the old `app/` code and its data, as a working reference; they are not rewired onto the new application layer, because that work would be thrown away when React replaces them. v2 therefore has no screens on its own data until the React screens arrive, and ships only once they cover the main workflows. (This replaces an earlier plan to run the NiceGUI screens on the new layer meanwhile.)

## Considered Options

- **Keep NiceGUI with a design system on top** — rejected: lower ceiling on layout control and large-table performance, no static checking.
