// The newest assessment's lowest windows, boxed on a scan's strip (the Readings and 3D tabs): its 12
// lowest windows under the red limit, each with the rows the engine slices for it. None when the
// newest assessment is of other readings. Levels and lives come from the backend.
import { fetchAssessmentResults, type AssessmentState } from "@/api/client";

import type { StripWindow } from "./ScanStrip";
import { windowRows } from "./windowRows";

export const LOW_WINDOWS = 12;

export type LowWindows = { windows: StripWindow[]; note: string | null };

export async function lowWindowsOf(newest: AssessmentState | undefined, nRows: number): Promise<LowWindows> {
  if (!newest || newest.readings_changed) return { windows: [], note: newest ? "the newest assessment is of other readings" : null };
  const r = await fetchAssessmentResults(newest.assessment_id);
  const sizes = { width: Number(r.inputs.global_window_points), step: Number(r.inputs.global_window_step_points), offset: Number(r.inputs.global_start_col_points) };
  const lowest = new Map<number, { years: number; check: string }>();
  for (const a of r.along) {
    a.window_num.forEach((k, i) => {
      const y = a.remaining_life_years[i];
      if (y === null || y === undefined || y >= r.limits.red_below) return;
      const was = lowest.get(k);
      if (!was || y < was.years) lowest.set(k, { years: y, check: a.check });
    });
  }
  const worst = [...lowest].sort((x, y) => x[1].years - y[1].years).slice(0, LOW_WINDOWS);
  return {
    windows: worst.flatMap(([k, w]) => {
      const rows = windowRows(nRows, sizes, k);   // as the engine slices them
      return rows ? [{ first: rows[0], end: rows[1], title: `Window ${k}: ${w.years.toFixed(1)} years (${w.check.replace("_", " ")})` }] : [];
    }),
    note: worst.length ? `boxed: the ${worst.length === LOW_WINDOWS ? `${LOW_WINDOWS} lowest windows` : `${worst.length} windows`} under ${r.limits.red_below} years` : null,
  };
}
