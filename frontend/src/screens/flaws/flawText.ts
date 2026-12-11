// How a flaw is described in words, apart from React: its state, weld, histogram, failure and crack in words, as
// the lists, previews and the flaw batch show them, and the overview's types. States come from the
// backend; nothing here judges a remaining life.
import type { FlawRow, FlawState, Schemas } from "../../api/client.ts";
import { withLabels } from "./flawFields.ts";

export type FlawsOverview = Schemas["FlawsOverview"];
export type FlawGroup = Schemas["FlawGroup"];
export type FlawSummary = Schemas["FlawSummary"];

export const STATE_LABEL: Record<FlawState, string> = {
  not_ready: "Not ready",
  never: "Not assessed",
  stale: "Stale",
  older_engine: "Older engine",
  up_to_date: "Up to date",
};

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

const mm = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** "1.6 · 4.0 · –": a, 2c and p in mm (p only for an embedded crack), or a dash before its inputs are set. */
export function crackText(row: Pick<FlawRow, "initial_a_mm" | "initial_2c_mm" | "embedment_p_mm">): string {
  if (row.initial_a_mm == null || row.initial_2c_mm == null) return "–";
  return [row.initial_a_mm, row.initial_2c_mm, row.embedment_p_mm].map((v) => (v == null ? "–" : mm.format(v))).join(" · ");
}
