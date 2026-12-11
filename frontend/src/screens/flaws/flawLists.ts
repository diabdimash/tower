// The Flaws and Flaw batches lists, apart from React: the same rules as Scans and Batches
// (scanList/lists.ts). Flaws lists the flaws in no flaw batch, most recent activity first, or by
// when made, or name; a search there also counts the flaws it finds in flaw batches. Flaw batches
// lists every flaw batch (empty ones too); one found only by its flaws keeps just those. A preset
// (from the fatigue presets screen) keeps only the flaws last filled from it, in both.
import type { FlawBatch, FlawRow } from "../../api/client.ts";
import { entriesOf, matches, words, type Entry, type Order } from "../scanList/lists.ts";
import { type FlawGroup, weldText } from "./flawText.ts";

/** A flaw's last activity: when it was made, or assessed since. */
export function flawActivity(r: Pick<FlawRow, "created_at" | "answer">): string {
  const assessed = r.answer?.created_at ?? "";
  return assessed > r.created_at ? assessed : r.created_at;
}

const byName = new Intl.Collator("en", { numeric: true, sensitivity: "base" });

export function sortFlaws(rows: FlawRow[], order: Order): FlawRow[] {
  const out = [...rows];
  if (order === "name") return out.sort((a, b) => byName.compare(a.name, b.name));
  if (order === "made") return out.sort((a, b) => b.created_at.localeCompare(a.created_at));
  return out.sort((a, b) => flawActivity(b).localeCompare(flawActivity(a)));
}

/** What a search finds a flaw by: its name, weld, preset and histogram source. */
const flawText = (r: FlawRow) => [r.name, weldText(r), r.preset?.name, r.histogram?.source_name].filter(Boolean).join(" ");
const kept = (r: FlawRow, ws: string[], preset: string | null) => (!preset || r.preset?.id === preset) && (!ws.length || matches(flawText(r), ws));

/** Flaws in no flaw batch, found and ordered; and how many flaws inside flaw batches are also found. */
export function flawSingles(groups: FlawGroup[], query: string, order: Order, preset: string | null = null): { rows: FlawRow[]; inBatches: number } {
  const ws = words(query);
  const own = groups.find((g) => !g.batch)?.rows ?? [];
  const rows = sortFlaws(own.filter((r) => kept(r, ws, preset)), order);
  const looking = ws.length > 0 || preset !== null;
  const inBatches = looking ? groups.filter((g) => g.batch).reduce((n, g) => n + g.rows.filter((r) => kept(r, ws, preset)).length, 0) : 0;
  return { rows, inBatches };
}

export type FlawBatchEntry = Entry<FlawBatch, FlawGroup, FlawRow>;

/** Every flaw batch on Flaw batches (its flaws come in its own order); a preset keeps only the flaws filled from it. */
export function flawBatchEntries(groups: FlawGroup[], batches: FlawBatch[], query: string, order: Order, preset: string | null = null): FlawBatchEntry[] {
  const ws = words(query);
  return entriesOf<FlawBatch, FlawRow, FlawGroup>(groups, batches, order, {
    searching: ws.length > 0 || preset !== null,
    activity: flawActivity,
    batchFound: (b) => !preset && matches(`${b.name} ${b.description ?? ""}`, ws),
    rowFound: (r) => kept(r, ws, preset),
  });
}
