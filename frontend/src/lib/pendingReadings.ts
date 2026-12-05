// Readings changed in a window's editor and not saved yet (M9 review): anything that would close the
// editor (stepping or closing the window, another check tab or assessment, leaving the page) asks first.
let pending = 0;

/** The open window's editor says how many readings it holds changed (0 when it closes or saves). */
export function setPendingReadings(n: number): void {
  pending = n;
}

/** True when nothing is unsaved, or the engineer agrees to drop it. */
export function mayDiscardReadings(): boolean {
  if (!pending) return true;
  const ok = window.confirm(`${pending} changed reading${pending === 1 ? " is" : "s are"} not saved. Discard ${pending === 1 ? "it" : "them"}?`);
  if (ok) pending = 0;
  return ok;
}
