// npm test: the flaw list's filters, sorting, address and wording.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawRow } from "../../api/client.ts";
import {
  failureLabel, histogramText, keepsFlaw, listSearch, nextSort, parseList, stateCounts, stateWhy, visibleFlaws, weldText,
  type ListState,
} from "./listState.ts";

type Some = { name: string; added: string; state?: FlawRow["state"]; batch?: string | null; preset?: string | null; life?: number | null; v1?: number | null; source?: string | null };

function flaw({ name, added, state = "up_to_date", batch = null, preset = null, life = null, v1, source = null }: Some): FlawRow {
  return {
    id: `f-${name}`,
    name,
    created_at: `2026-11-${added}T00:00:00Z`,
    batch: batch ? { id: `b-${batch}`, name: batch } : null,
    preset: preset ? { id: `p-${preset}`, name: preset } : null,
    weld_type: state === "not_ready" ? null : "B",
    crack_location: state === "not_ready" ? null : "EXT",
    histogram: source
      ? { fingerprint: "h", source: `C:\\data\\${source}`, source_name: source, water_depth_ft: 3200, zone: "B", captured_at: "2026-11-01T00:00:00Z", bins: 40, cycles_per_year: 1e6 }
      : null,
    state,
    why: state === "stale" ? ["inputs changed: initial_a_mm"] : state === "not_ready" ? ["no inputs yet", "no stress histogram chosen"] : [],
    answer: life === null ? null : { assessment_id: "a", created_at: "2026-11-02T00:00:00Z", engine_version: "2.0", remaining_life_years: life, failure_mode: "FAD_EXCEEDED", final_a_mm: 3, final_2c_mm: 9 },
    v1: v1 === undefined ? null : { remaining_life_years: v1, failure_mode: "FAD" },
  };
}

const rows = [
  flaw({ name: "J-10", added: "03", batch: "Riser A", preset: "Gulf", life: 22, v1: 21.9, source: "Gulf 2024" }),
  flaw({ name: "J-2", added: "05", batch: "Riser A", state: "stale", life: 40 }),
  flaw({ name: "J-3", added: "01", state: "not_ready" }),
  flaw({ name: "K-1", added: "04", batch: "Riser B", state: "never" }),
];
const none: ListState = { batch: { kind: "all" }, preset: null, show: null, q: "", sort: null, dir: "asc" };
const names = (r: FlawRow[]) => r.map((f) => f.name);

test("newest first until a column is chosen", () => {
  assert.deepEqual(names(visibleFlaws(rows, none)), ["J-2", "K-1", "J-10", "J-3"]);
});

test("a column sorts naturally, empty values last both ways", () => {
  assert.deepEqual(names(visibleFlaws(rows, { ...none, sort: "name" })), ["J-2", "J-3", "J-10", "K-1"]);
  assert.deepEqual(names(visibleFlaws(rows, { ...none, sort: "life" })), ["J-10", "J-2", "K-1", "J-3"]);
  assert.deepEqual(names(visibleFlaws(rows, { ...none, sort: "life", dir: "desc" })), ["J-2", "J-10", "K-1", "J-3"]);
});

test("header clicks go ascending, descending, then back to newest first", () => {
  const a = nextSort(none, "life");
  assert.deepEqual([a.sort, a.dir], ["life", "asc"]);
  const d = nextSort(a, "life");
  assert.deepEqual([d.sort, d.dir], ["life", "desc"]);
  const back = nextSort(d, "life");
  assert.deepEqual([back.sort, back.dir], [null, "asc"]);
});

test("filters: a flaw batch, those in none, a state, and every typed word", () => {
  assert.deepEqual(names(visibleFlaws(rows, { ...none, batch: { kind: "batch", batchId: "b-Riser A" } })), ["J-2", "J-10"]);
  assert.deepEqual(names(visibleFlaws(rows, { ...none, batch: { kind: "none" } })), ["J-3"]);
  assert.deepEqual(names(visibleFlaws(rows, { ...none, show: "never" })), ["K-1"]);
  assert.deepEqual(names(visibleFlaws(rows, { ...none, preset: "p-Gulf" })), ["J-10"]);   // those last filled from a preset
  assert.equal(keepsFlaw(rows[0]!, { ...none, q: "riser gulf" }), true);    // batch and preset (or source) names count
  assert.equal(keepsFlaw(rows[1]!, { ...none, q: "riser gulf" }), false);
  assert.equal(keepsFlaw(rows[0]!, { ...none, q: "2024" }), true);
});

test("the address keeps only what isn't the default, and reads back the same", () => {
  assert.equal(listSearch(none), "");
  const s: ListState = { batch: { kind: "none" }, preset: "p-Gulf", show: "stale", q: " j 1 ", sort: "life", dir: "desc" };
  assert.equal(listSearch(s), "?batch=none&preset=p-Gulf&show=stale&q=j+1&sort=life&dir=desc");
  assert.deepEqual(parseList(listSearch(s)), { ...s, q: "j 1" });
  assert.deepEqual(parseList("?show=nonsense&sort=nonsense"), none);
});

test("wording", () => {
  assert.equal(weldText(rows[0]!), "Pipe-pipe (B) · External");
  assert.equal(weldText(rows[2]!), "–");
  assert.equal(histogramText(rows[0]!.histogram), "3,200 ft · zone B · Gulf 2024");
  assert.equal(histogramText({ ...rows[0]!.histogram!, source_name: null, source: "D:\\hist\\GoM\\" }), "3,200 ft · zone B · GoM");
  assert.equal(stateWhy(rows[2]!), "No inputs yet; no stress histogram chosen");
  assert.equal(stateWhy(rows[3]!), "Ready, never assessed");
  assert.equal(stateWhy(rows[0]!), "");
  assert.equal(stateWhy(rows[1]!), "Inputs changed: Depth (a)");   // the backend names inputs; the list says their labels
  assert.equal(failureLabel("FAD_EXCEEDED"), "FAD exceeded");
  assert.equal(failureLabel("SOMETHING_NEW"), "SOMETHING_NEW");
  assert.equal(failureLabel(null), "–");
  assert.deepEqual(stateCounts(rows), { not_ready: 1, never: 1, stale: 1, older_engine: 0, up_to_date: 1 });
});
