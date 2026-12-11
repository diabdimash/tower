// The batch table's logic, apart from React: its three views and their
// columns, sorting and filtering (kept in the address), and how a scan's
// state is described. Levels and states come from the backend; nothing here
// judges a remaining life.
import type { BatchOverview, BatchRow, ScanQuality } from "../../api/client.ts";
import type { InputKey } from "../assessment/inputFields.ts";
import { inputsView, presetText } from "./inputsView.ts";
import { CHECK_NAME } from "../../lib/checks.ts";

export type View = "results" | "inputs" | "quality";
export type ScanState = BatchRow["state"];
/** What a summary count picks: a level of the lowest remaining life, or a state. */
export type Show = "red" | "amber" | "ok" | ScanState;
export type Dir = "asc" | "desc";

/** The inputs view's columns: v1's (the default), v1's and the other inputs that differ, or every input. */
export type Cols = "v1" | "differ" | "all";
export type TableState = { view: View; sort: string | null; dir: Dir; show: Show | null; q: string; cols: Cols };
const COLS: Cols[] = ["v1", "differ", "all"];

const VIEWS: View[] = ["results", "inputs", "quality"];
const SHOWS: Show[] = ["red", "amber", "ok", "up_to_date", "stale", "older_engine", "failed", "not_assessed", "no_inputs"];

export function parseTable(search: string): TableState {
  const p = new URLSearchParams(search);
  const view = p.get("view") as View;
  const show = p.get("show") as Show;
  return {
    view: VIEWS.includes(view) ? view : "inputs",   // a batch opens on its inputs
    sort: p.get("sort") || null,
    dir: p.get("dir") === "desc" ? "desc" : "asc",
    show: SHOWS.includes(show) ? show : null,
    q: p.get("q") ?? "",
    cols: COLS.includes(p.get("cols") as Cols) ? (p.get("cols") as Cols) : "v1",
  };
}

/** The address's query for a table state, leaving out what is the default. */
export function tableSearch(t: TableState): string {
  const p = new URLSearchParams();
  if (t.view !== "inputs") p.set("view", t.view);
  if (t.sort) {
    p.set("sort", t.sort);
    if (t.dir === "desc") p.set("dir", "desc");
  }
  if (t.show) p.set("show", t.show);
  if (t.q.trim()) p.set("q", t.q.trim());
  if (t.cols !== "v1" && t.view === "inputs") p.set("cols", t.cols);
  const s = p.toString();
  return s ? `?${s}` : "";
}

export const STATE_LABEL: Record<ScanState, string> = {
  up_to_date: "Up to date",
  stale: "Stale",
  older_engine: "Older engine",
  failed: "Failed",
  not_assessed: "Not assessed",
  no_inputs: "No inputs",
};

/** Why a scan is in its state, in a sentence; empty when there is nothing to say. */
export function stateWhy(row: BatchRow, labels: Record<string, string>, engineNow?: string): string {
  if (row.state === "failed") return `Its last run failed: ${row.failure ?? "no reason given"}`;
  if (row.state === "no_inputs") return "No inputs set yet";
  if (row.state === "not_assessed") return "Never assessed";
  if (row.state === "older_engine") {
    return `Made by engine ${row.assessment?.engine_version ?? "?"}${engineNow ? `; this is ${engineNow}` : ""}`;
  }
  if (row.state !== "stale") return "";
  const parts: string[] = [];
  if (row.assessment?.readings_changed) {
    parts.push(`readings saved since (assessed on v${row.assessment.readings_version ?? "?"}, now v${row.scan.version})`);
  }
  if (row.inputs_cleared) parts.push("inputs cleared since");
  else if (row.changed_inputs.length) {
    parts.push(`inputs changed since: ${row.changed_inputs.map((k) => labels[k] ?? k).join(", ")}`);
  }
  return parts.length ? `${parts[0]![0]!.toUpperCase()}${parts.join("; ").slice(1)}` : "";
}

type Value = number | string | null;
export type Format = "years" | "int" | "1" | "3" | "upto3" | "num" | "pct" | "text";   // upto3: every place a value has, 1 to 3; num: up to 3
export type Column = {
  key: string;
  label: string;
  hint?: string;   // the header's full name, when its label is short
  unit?: string;
  format: Format;
  value: (row: BatchRow, quality: ScanQuality["summary"] | undefined) => Value;
  /** the level the backend gave this value, for colour */
  level?: (row: BatchRow) => BatchRow["lowest_level"];
  /** the inputs view: the inputs the column shows, how many values they have across the batch ("3 values"), drawn in mono */
  keys?: InputKey[];
  spread?: string;
  mono?: boolean;
};

const check = (row: BatchRow, name: string) => row.checks.find((c) => c.check === name);

// v1's Results columns, in its order and always all of them: preset, the four checks, the
// two CF sensitivity answers, and the lowest. A CF check's (S) is empty when its study wasn't run.
function resultColumns(): Column[] {
  const cols: Column[] = [{ key: "preset", label: "Preset", format: "text", value: presetText }];
  for (const name of ["collapse", "burst", "cf_bottom", "cf_top"]) {
    cols.push({
      key: name,
      label: `${CHECK_NAME[name] ?? name} RL`,
      hint: `${CHECK_NAME[name] ?? name}: its lowest remaining life`,
      unit: "years",
      format: "years",
      value: (r) => check(r, name)?.remaining_life_years ?? null,
      level: (r) => check(r, name)?.level ?? null,
    });
  }
  for (const name of ["cf_bottom", "cf_top"]) {
    cols.push({
      key: `${name}_sens`,
      label: `${CHECK_NAME[name]} (S)`,
      hint: `${CHECK_NAME[name]}: the sensitivity study's lowest critical remaining life, when the study was run. It replaces the check's own in Min RL`,
      unit: "years",
      format: "years",
      value: (r) => check(r, name)?.sensitivity_years ?? null,
      level: (r) => check(r, name)?.sensitivity_level ?? null,
    });
  }
  cols.push({
    key: "lowest",
    label: "Min RL",
    hint: "The lowest of the checks' remaining lives; a CF check run with the sensitivity study counts by its (S)",
    unit: "years",
    format: "years",
    value: (r) => r.lowest_remaining_life_years,
    level: (r) => r.lowest_level,
  });
  return cols;
}

// v1's Quality columns, in its order.
const QUALITY_COLUMNS: Column[] = [
  { key: "valid_pct", label: "Cleanliness", hint: "The share of the readings that are valid", unit: "%", format: "pct", value: (_, q) => q?.valid_pct ?? null },
  { key: "total", label: "Total cells", format: "int", value: (_, q) => q?.total ?? null },
  { key: "no_reading", label: "Empty", hint: "Cells with no reading", format: "int", value: (_, q) => q?.excluded.no_reading ?? null },
  { key: "negative", label: "Negative", format: "int", value: (_, q) => q?.excluded.negative ?? null },
  { key: "above_limit", label: "Above limit", hint: "Readings above the upper reading limit", format: "int", value: (_, q) => q?.excluded.above_limit ?? null },
  { key: "below_min_real", label: "Below min", hint: "Readings below the min real value", format: "int", value: (_, q) => q?.excluded.below_min_real ?? null },
  { key: "valid", label: "Valid", hint: "Valid readings", format: "int", value: (_, q) => q?.valid ?? null },
];

export function columnsFor(view: View, overview: BatchOverview | null, cols: Cols = "v1"): Column[] {
  if (view === "inputs") return inputsView(overview?.rows ?? [], cols).columns;
  return view === "results" ? resultColumns() : QUALITY_COLUMNS;
}

/** The columns every view starts with, sortable too. */
export const NAME_COLUMN: Column = { key: "name", label: "Name", format: "text", value: (r) => r.scan.name };
export const STATE_COLUMN: Column = { key: "state", label: "State", format: "text", value: (r) => STATE_ORDER.indexOf(r.state) };
// Worst first when sorted ascending: what needs attention
const STATE_ORDER: ScanState[] = ["failed", "no_inputs", "not_assessed", "stale", "older_engine", "up_to_date"];

/** The table state with its sort dropped when the view has no such column (for example, a link from another view). */
export function withValidSort(state: TableState, columns: Column[]): TableState {
  const keys = [NAME_COLUMN, STATE_COLUMN, ...columns].map((c) => c.key);
  return state.sort && !keys.includes(state.sort) ? { ...state, sort: null, dir: "asc" } : state;
}

export function keepsRow(row: BatchRow, show: Show | null, q: string): boolean {
  if (show === "red" || show === "amber" || show === "ok") {
    if (row.lowest_level !== show) return false;
  } else if (show && row.state !== show) return false;
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const text = `${row.scan.name} ${row.preset?.name ?? ""}`.toLowerCase();
  return words.every((w) => text.includes(w));
}

/** The rows the table shows: filtered, then sorted by the column (empty values last either way), else in the batch's order. */
export function visibleRows(
  rows: BatchRow[],
  state: TableState,
  columns: Column[],
  quality: Record<string, ScanQuality["summary"]>,
): BatchRow[] {
  const kept = rows.filter((r) => keepsRow(r, state.show, state.q));
  const col = [NAME_COLUMN, STATE_COLUMN, ...columns].find((c) => c.key === state.sort);
  if (!col) return kept;
  const sign = state.dir === "desc" ? -1 : 1;
  return [...kept].sort((a, b) => {
    const x = col.value(a, quality[a.scan.id]);
    const y = col.value(b, quality[b.scan.id]);
    if (x === null || y === null) return x === y ? a.position - b.position : x === null ? 1 : -1;
    const c = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), undefined, { numeric: true });
    return sign * c || a.position - b.position;
  });
}

/** A header click: ascending, then descending, then back to the batch's order. */
export function nextSort(state: TableState, key: string): TableState {
  if (state.sort !== key) return { ...state, sort: key, dir: "asc" };
  if (state.dir === "asc") return { ...state, dir: "desc" };
  return { ...state, sort: null, dir: "asc" };
}

const f1 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const f3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const fUpTo3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 3 });
const fNum = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });
const fInt = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

export function formatCell(value: Value, format: Format): string {
  if (value === null) return "–";
  if (typeof value === "string" || format === "text") return String(value);
  if (format === "years" || format === "1") return f1.format(value);
  if (format === "pct") return `${f1.format(value)}%`;
  if (format === "int") return fInt.format(value);
  if (format === "upto3") return fUpTo3.format(value);
  if (format === "num") return fNum.format(value);
  return f3.format(value);
}
