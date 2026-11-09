// The flaw list's logic, apart from React: what it shows (a flaw batch, those
// in none, a state, typed words), its sorting, all kept in the address, and
// how a flaw's state, weld, histogram and answer are said. States come from the
// backend; nothing here judges a remaining life.
import type { FlawRow, FlawState } from "../../api/client.ts";
import { filterParam, parseFilter, type BatchFilter } from "../batches/batchNames.ts";
import { withLabels } from "./flawFields.ts";

export type Dir = "asc" | "desc";
/** preset: only the flaws last filled from this fatigue preset (from the presets screen). */
export type ListState = { batch: BatchFilter; preset: string | null; show: FlawState | null; q: string; sort: string | null; dir: Dir };

const STATES: FlawState[] = ["not_ready", "never", "stale", "older_engine", "up_to_date"];   // as the state filter offers them

export const STATE_LABEL: Record<FlawState, string> = {
  not_ready: "Not ready",
  never: "Not assessed",
  stale: "Stale",
  older_engine: "Older engine",
  up_to_date: "Up to date",
};

export function parseList(search: string): ListState {
  const p = new URLSearchParams(search);
  const show = p.get("show") as FlawState;
  const sort = p.get("sort");
  return {
    batch: parseFilter(p.get("batch")),
    preset: p.get("preset") || null,
    show: STATES.includes(show) ? show : null,
    q: p.get("q") ?? "",
    sort: sort && COLUMNS.some((c) => c.key === sort) ? sort : null,
    dir: p.get("dir") === "desc" ? "desc" : "asc",
  };
}

/** The address's query for a list state, leaving out what is the default. */
export function listSearch(s: ListState): string {
  const p = new URLSearchParams();
  const batch = filterParam(s.batch);
  if (batch) p.set("batch", batch);
  if (s.preset) p.set("preset", s.preset);
  if (s.show) p.set("show", s.show);
  if (s.q.trim()) p.set("q", s.q.trim());
  if (s.sort) {
    p.set("sort", s.sort);
    if (s.dir === "desc") p.set("dir", "desc");
  }
  const text = p.toString();
  return text ? `?${text}` : "";
}

// v1's names for them (engine/fatigue/types.py)
export const WELD_LABEL: Record<string, string> = { B: "Pipe-pipe (B)", A: "Box end (A)", C: "Pin end (C)" };
export const LOCATION_LABEL: Record<string, string> = {
  EXT: "External",
  INT: "Internal",
  EMB: "Embedded",
  PLT: "Plate surface",
  EPL: "Embedded in plate",
};
// The engine's failure modes and the older names v1 stored, as v1 shows them (engine/fatigue/types.py)
const FAILURE_LABEL: Record<string, string> = {
  STABLE: "Stable (max years)",
  MAX_YEARS: "Max years reached",
  FAD_EXCEEDED: "FAD exceeded",
  CRACK_THROUGH: "Through-wall",
  GEOMETRY_LIMIT: "Geometry limit",
  FAD: "FAD failure",
  WALL: "Wall penetration",
  MAX_CYCLES: "Max cycles",
};

export function failureLabel(mode: string | null | undefined): string {
  return mode ? (FAILURE_LABEL[mode] ?? mode) : "–";
}

/** "Pipe-pipe (B) · External", or a dash before its inputs are set. */
export function weldText(row: Pick<FlawRow, "weld_type" | "crack_location">): string {
  if (!row.weld_type) return "–";
  const where = row.crack_location ? (LOCATION_LABEL[row.crack_location] ?? row.crack_location) : null;
  return [WELD_LABEL[row.weld_type] ?? row.weld_type, where].filter(Boolean).join(" · ");
}

const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });

/** "3,200 ft · zone B · Gulf 2024": its depth and zone, then the source's name (else its folder's last part). */
export function histogramText(h: FlawRow["histogram"] | undefined): string {
  if (!h) return "–";
  const source = h.source_name || h.source.split(/[\\/]/).filter(Boolean).pop() || h.source;
  return `${depthFormat.format(h.water_depth_ft)} ft · zone ${h.zone} · ${source}`;
}

/** Why a flaw is in its state, in a sentence; empty when there is nothing to say. */
export function stateWhy(row: Pick<FlawRow, "state" | "why">): string {
  if (row.state === "never") return "Ready, never assessed";
  if (!row.why.length) return "";
  const text = withLabels(row.why.join("; "));
  return text[0]!.toUpperCase() + text.slice(1);
}

type Value = number | string | null;
type Column = { key: string; value: (row: FlawRow) => Value };

export const COLUMNS: Column[] = [
  { key: "name", value: (r) => r.name },
  { key: "batch", value: (r) => r.batch?.name ?? null },
  { key: "preset", value: (r) => r.preset?.name ?? null },
  { key: "weld", value: (r) => (r.weld_type ? weldText(r) : null) },
  { key: "histogram", value: (r) => (r.histogram ? histogramText(r.histogram) : null) },
  { key: "life", value: (r) => r.answer?.remaining_life_years ?? null },
  { key: "v1", value: (r) => r.v1?.remaining_life_years ?? null },
  { key: "added", value: (r) => r.created_at },
];

export function keepsFlaw(row: FlawRow, s: Pick<ListState, "batch" | "preset" | "show" | "q">): boolean {
  if (s.preset && row.preset?.id !== s.preset) return false;
  if (s.batch.kind === "none" && row.batch) return false;
  if (s.batch.kind === "batch" && row.batch?.id !== s.batch.batchId) return false;
  if (s.show && row.state !== s.show) return false;
  const words = s.q.toLowerCase().split(/\s+/).filter(Boolean);
  const text = [row.name, row.batch?.name, row.preset?.name, row.histogram?.source_name].filter(Boolean).join(" ").toLowerCase();
  return words.every((w) => text.includes(w));
}

/** The rows shown: filtered, then sorted by the column (empty values last either way), else newest first. */
export function visibleFlaws(rows: FlawRow[], s: ListState): FlawRow[] {
  const kept = rows.filter((r) => keepsFlaw(r, s));
  const newest = (a: FlawRow, b: FlawRow) => b.created_at.localeCompare(a.created_at) || a.id.localeCompare(b.id);
  const col = COLUMNS.find((c) => c.key === s.sort);
  if (!col) return kept.sort(newest);
  const sign = s.dir === "desc" ? -1 : 1;
  return kept.sort((a, b) => {
    const x = col.value(a);
    const y = col.value(b);
    if (x === null || y === null) return x === y ? newest(a, b) : x === null ? 1 : -1;
    const c = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), undefined, { numeric: true });
    return sign * c || newest(a, b);
  });
}

/** A header click: ascending, then descending, then back to newest first. */
export function nextSort(s: ListState, key: string): ListState {
  if (s.sort !== key) return { ...s, sort: key, dir: "asc" };
  if (s.dir === "asc") return { ...s, dir: "desc" };
  return { ...s, sort: null, dir: "asc" };
}

/** How many flaws are in each state, for the state filter's options. */
export function stateCounts(rows: FlawRow[]): Record<FlawState, number> {
  const counts = Object.fromEntries(STATES.map((s) => [s, 0])) as Record<FlawState, number>;
  for (const r of rows) counts[r.state] += 1;
  return counts;
}

export { STATES };
