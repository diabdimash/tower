// npm test: the batch table's views, sorting, filtering, address and state wording.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { BatchOverview, BatchRow } from "../../api/client.ts";
import { columnsFor, formatCell, keepsRow, nextSort, parseTable, stateWhy, tableSearch, visibleRows, withValidSort, type TableState } from "./tableState.ts";

type Partial = { name: string; state?: BatchRow["state"]; lowest?: number | null; level?: BatchRow["lowest_level"]; cf?: number | null; sens?: number | null };

function row({ name, state = "up_to_date", lowest = null, level = null, cf = null, sens = null }: Partial, position: number): BatchRow {
  return {
    position,
    scan: { id: `s${position}`, name, n_rows: 10, n_cols: 4, fingerprint: "f", version: 2, created_at: "2026-11-07T00:00:00Z", batch_id: "b" },
    state,
    assessment: null,
    changed_inputs: [],
    inputs_cleared: false,
    failure: null,
    checks: [
      { check: "collapse", ran: true, remaining_life_years: lowest, level, by_sensitivity: false },
      { check: "burst", ran: false, by_sensitivity: false },
      { check: "cf_bottom", ran: true, remaining_life_years: cf, level: null, sensitivity_years: sens, sensitivity_level: null, by_sensitivity: sens != null },
      { check: "cf_top", ran: true, remaining_life_years: null, level: null, by_sensitivity: false },
    ],
    lowest_remaining_life_years: lowest,
    lowest_level: level,
    inputs: null,
    preset: name.startsWith("BVS") ? { id: "p", name: "FT-H Booster" } : null,
    changed_from_preset: [],
  } as BatchRow;
}

const rows = [
  row({ name: "JOINT-10", lowest: 12, level: "red", cf: 30 }, 1),
  row({ name: "JOINT-2", lowest: 60, level: "ok", cf: 60, sens: 70 }, 2),
  row({ name: "BVS-7", state: "stale", lowest: 35, level: "amber" }, 3),
  row({ name: "JOINT-3", state: "not_assessed" }, 4),
];
const base: TableState = { view: "results", sort: null, dir: "asc", show: null, q: "", cols: "v1" };

test("the table's state lives in the address, defaults left out", () => {
  const opened: TableState = { ...base, view: "inputs" };   // a batch opens on its inputs
  assert.equal(tableSearch(opened), "");
  assert.equal(tableSearch(base), "?view=results");
  const t: TableState = { view: "quality", sort: "lowest", dir: "desc", show: "stale", q: " bvs ", cols: "v1" };
  assert.equal(tableSearch(t), "?view=quality&sort=lowest&dir=desc&show=stale&q=bvs");
  assert.deepEqual(parseTable(tableSearch(t)), { ...t, q: "bvs" });
  assert.deepEqual(parseTable("?view=sideways&show=purple&dir=up"), opened);
});

test("results columns are v1's, always all of them: preset, each check, both sensitivity answers, then the lowest", () => {
  const want = ["preset", "collapse", "burst", "cf_bottom", "cf_top", "cf_bottom_sens", "cf_top_sens", "lowest"];
  assert.deepEqual(columnsFor("results", { rows } as BatchOverview).map((c) => c.key), want);
  assert.deepEqual(columnsFor("results", { rows: rows.slice(0, 1) } as BatchOverview).map((c) => c.key), want);
  assert.deepEqual(columnsFor("results", null).map((c) => c.label), ["Preset", "Collapse RL", "Burst RL", "CF bottom RL", "CF top RL", "CF bottom (S)", "CF top (S)", "Min RL"]);
});

test("sorting puts empty values last both ways and ties in batch order; a third click goes back to the batch's order", () => {
  const cols = columnsFor("results", { rows } as BatchOverview);
  const names = (t: TableState) => visibleRows(rows, t, cols, {}).map((r) => r.scan.name);
  assert.deepEqual(names({ ...base, sort: "lowest" }), ["JOINT-10", "BVS-7", "JOINT-2", "JOINT-3"]);
  assert.deepEqual(names({ ...base, sort: "lowest", dir: "desc" }), ["JOINT-2", "BVS-7", "JOINT-10", "JOINT-3"]);
  assert.deepEqual(names({ ...base, sort: "name" }), ["BVS-7", "JOINT-2", "JOINT-3", "JOINT-10"]);   // numbers in names as numbers
  assert.deepEqual(names({ ...base, sort: "state" }), ["JOINT-3", "BVS-7", "JOINT-10", "JOINT-2"]);   // what needs attention first
  let t = nextSort(base, "lowest");
  assert.deepEqual([t.sort, t.dir], ["lowest", "asc"]);
  t = nextSort(t, "lowest");
  assert.deepEqual([t.sort, t.dir], ["lowest", "desc"]);
  assert.equal(nextSort(t, "lowest").sort, null);
});

test("a summary count and typed words filter the rows", () => {
  assert.deepEqual(rows.filter((r) => keepsRow(r, "red", "")).map((r) => r.scan.name), ["JOINT-10"]);
  assert.deepEqual(rows.filter((r) => keepsRow(r, "stale", "")).map((r) => r.scan.name), ["BVS-7"]);
  assert.deepEqual(rows.filter((r) => keepsRow(r, null, "booster")).map((r) => r.scan.name), ["BVS-7"]);   // the preset's name counts
  assert.deepEqual(rows.filter((r) => keepsRow(r, null, "joint 1")).map((r) => r.scan.name), ["JOINT-10"]);
});

test("a state is said with its reason, in the inputs' own names", () => {
  const stale = {
    ...rows[2]!,
    changed_inputs: ["years_service", "rsfa"],
    assessment: { readings_changed: true, readings_version: 1 },
  } as BatchRow;
  assert.equal(
    stateWhy(stale, { years_service: "Years in service", rsfa: "RSFa" }),
    "Readings saved since (assessed on v1, now v2); inputs changed since: Years in service, RSFa",
  );
  assert.equal(stateWhy({ ...rows[0]!, state: "failed", failure: "no windows" } as BatchRow, {}), "Its last run failed: no windows");
  assert.equal(stateWhy({ ...rows[0]!, state: "older_engine", assessment: { engine_version: "1.0.7" } } as BatchRow, {}, "2.0.0"), "Made by engine 1.0.7; this is 2.0.0");
  assert.equal(stateWhy(rows[0]!, {}), "");
});

test("cells keep their precision, and empty is a dash", () => {
  assert.equal(formatCell(12.04, "years"), "12.0");
  assert.equal(formatCell(86.146, "pct"), "86.1%");
  assert.equal(formatCell(41867, "int"), "41,867");
  assert.equal(formatCell(0.5, "3"), "0.500");
  // a min real value shows every place it has, up to 3 (v1's own inputs hold 22.86 and 12.001)
  assert.deepEqual([10.8, 22.86, 12.001, 12.00012, 11].map((v) => formatCell(v, "upto3")), ["10.8", "22.86", "12.001", "12.0", "11.0"]);
  assert.equal(formatCell(null, "years"), "–");
  assert.equal(formatCell("Main Tube", "text"), "Main Tube");
});

test("a sort the view has no column for is dropped", () => {
  const quality = columnsFor("quality", null);
  const inputs = columnsFor("inputs", null);
  assert.equal(withValidSort({ ...base, view: "quality", sort: "valid_pct" }, quality).sort, "valid_pct");
  assert.equal(withValidSort({ ...base, view: "inputs", sort: "valid_pct", dir: "desc" }, inputs).sort, null);
  assert.equal(withValidSort({ ...base, view: "inputs", sort: "name" }, inputs).sort, "name");   // every view has these
  assert.equal(withValidSort({ ...base, view: "inputs", sort: "state" }, inputs).sort, "state");
});
