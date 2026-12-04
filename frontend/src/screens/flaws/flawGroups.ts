// The flaw list grouped by flaw batch (M9 slice 7), apart from React: which groups and flaws the
// filters keep, lowest remaining life first when asked, and how a group and a crack are said. The
// groups, their order and their counts come from the backend (/api/flaws/overview).
import type { FlawRow, Schemas } from "../../api/client.ts";
import { keepsFlaw, type ListState } from "./listState.ts";

export type FlawsOverview = Schemas["FlawsOverview"];
export type FlawGroup = Schemas["FlawGroup"];
export type FlawSummary = Schemas["FlawSummary"];

/** Lowest first is the list's one sort ("life"); anything else is each batch's own order. */
export const lowestFirst = (s: Pick<ListState, "sort">) => s.sort === "life";

/** The groups the filters keep, each with the flaws kept, in the order chosen. */
export function shownGroups(all: FlawsOverview, s: ListState): FlawGroup[] {
  return all.groups
    .map((g) => {
      let rows = g.rows.filter((r) => keepsFlaw(r, s));
      if (lowestFirst(s)) rows = [...rows].sort(byLife);
      return { ...g, rows };
    })
    .filter((g) => g.rows.length > 0);
}

/** Lowest remaining life first; flaws with no answer last, in their order. */
export function byLife(a: FlawRow, b: FlawRow): number {
  const x = a.answer?.remaining_life_years;
  const y = b.answer?.remaining_life_years;
  if (x == null || y == null) return (x == null ? 1 : 0) - (y == null ? 1 : 0);
  return x - y;
}

const mm = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** "1.6 · 4.0 · –": a, 2c and p in mm (p only for an embedded crack), or a dash before its inputs are set. */
export function crackText(row: Pick<FlawRow, "initial_a_mm" | "initial_2c_mm" | "embedment_p_mm">): string {
  if (row.initial_a_mm == null || row.initial_2c_mm == null) return "–";
  return [row.initial_a_mm, row.initial_2c_mm, row.embedment_p_mm].map((v) => (v == null ? "–" : mm.format(v))).join(" · ");
}

/** A group's line: "lowest 7.0 y · 1 stale, 2 without a histogram", or "60.0 y" for a group of one. */
export function groupText(s: FlawSummary): string {
  const rest = [
    s.stale && `${s.stale} stale`,
    s.older_engine && `${s.older_engine} older engine`,
    s.never && `${s.never} not assessed`,
    s.not_ready && `${s.not_ready} not ready`,
  ].filter(Boolean);
  const lowest = s.lowest ? `${s.flaws === 1 ? "" : "lowest "}${years.format(s.lowest.remaining_life_years)} y` : "no answers";
  return [lowest, rest.length ? rest.join(", ") : s.lowest ? "up to date" : null].filter(Boolean).join(" · ");
}
