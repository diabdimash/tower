// The scan rows a global window covers, as the engine slices them (engine/corrosion/assessment.py's
// window_rows, M9 review): the skipped rows go first unless that leaves none, a window is at most the
// scan's length, and a step of 0 or less is half a window.

/** Rows [first, end) of window k (1-based), or null when the scan has no such window. */
export function windowRows(nRows: number, inputs: { width: number; step: number; offset: number }, k: number): [number, number] | null {
  if (nRows <= 0) return null;
  const width = inputs.width <= 0 ? nRows : Math.min(inputs.width, nRows);
  const step = inputs.step <= 0 ? Math.max(1, Math.floor(width / 2)) : inputs.step;
  const offset = inputs.offset > 0 && inputs.offset < nRows ? inputs.offset : 0;
  const count = Math.max(0, Math.floor((nRows - offset - width) / step) + 1);
  if (k < 1 || k > count) return null;
  const first = offset + (k - 1) * step;
  return [first, first + width];
}
