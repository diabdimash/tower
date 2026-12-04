// npm test: a batch's inputs side by side, the inputs that differ first.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { BatchRow } from "../../api/client.ts";
import { checksText, feeds, inputsView, nowText, SHOWN_INPUTS } from "./inputsView.ts";

const INPUTS = {
  pipe_type: "Booster Line",
  external_diameter_in: 21.25,
  internal_diameter_in: 19.5,
  nominal_wall_in: 0.875,
  corrosion_rate_lml_mm_per_yr: 0.3,
  yield_capacity_psi: 80000,
  run_collapse: true,
  run_burst: true,
  run_cf_bottom: true,
  run_cf_top: true,
  run_cf_sensitivity: false,
};

function row(id: number, inputs: Record<string, unknown> | null, preset = "p1"): BatchRow {
  return {
    position: id,
    scan: { id: `s${id}`, name: `scan ${id}` },
    inputs: inputs && { ...INPUTS, ...inputs },
    preset: { id: preset, name: preset.toUpperCase() },
    changed_from_preset: [],
    checks: [],
  } as unknown as BatchRow;
}

test("only the inputs that differ are columns, the pipe's sizes and the checks each as one", () => {
  const rows = [row(1, {}), row(2, { corrosion_rate_lml_mm_per_yr: 0.747 }), row(3, { internal_diameter_in: 19.25, run_cf_sensitivity: true }), row(4, null)];
  const view = inputsView(rows, false);
  assert.deepEqual(view.columns.map((c) => c.label), ["OD · ID · Wall", "Corr. rate", "Checks"]);
  assert.deepEqual(view.columns.map((c) => c.spread), ["2 pipes", "2 values", "2 sets"]);
  assert.equal(view.columns[0]!.value(rows[2]!, undefined), "21.25 · 19.25 · 0.875");
  assert.equal(view.columns[0]!.value(rows[3]!, undefined), null);   // no inputs yet
  assert.equal(view.without, 1);
  assert.ok(view.same.some((s) => s.text === "yield 80,000 psi"));
  assert.ok(view.same.some((s) => s.text === "pipe type Booster Line"));
  assert.ok(!view.same.some((s) => s.key === "corrosion_rate_lml_mm_per_yr"));
});

test("every input shown has a column when all are asked for, those that differ first, and presets when they differ", () => {
  const rows = [row(1, {}), row(2, { yield_capacity_psi: 65000 }, "p2")];
  const all = inputsView(rows, true);
  assert.deepEqual(all.columns.slice(0, 2).map((c) => c.key), ["preset", "yield_capacity_psi"]);
  const keys = all.columns.flatMap((c) => c.keys ?? []);
  assert.deepEqual([...keys].sort(), [...SHOWN_INPUTS].sort());
  assert.equal(new Set(keys).size, keys.length);
  assert.deepEqual(all.same, []);
});

test("what an input feeds, the checks a scan runs and the values now are said in words", () => {
  assert.equal(feeds("corrosion_rate_lml_mm_per_yr"), "It feeds every check.");
  assert.equal(feeds("yield_capacity_psi"), "It feeds Collapse and Burst.");
  assert.equal(feeds("loss_mm"), "No check of a global assessment reads it.");
  assert.equal(checksText(row(1, { run_burst: false })), "Collapse, CF bottom, CF top");
  assert.equal(checksText(row(1, { run_cf_sensitivity: true })), "all 4 + sensitivity");
  const rows = [row(1, {}), row(2, { corrosion_rate_lml_mm_per_yr: 0.747 }), row(3, { corrosion_rate_lml_mm_per_yr: 0.231 })];
  assert.equal(nowText(rows, "corrosion_rate_lml_mm_per_yr"), "3 values, 0.231 to 0.747 mm/yr.");
  assert.equal(nowText(rows, "yield_capacity_psi"), "All 80,000 psi.");
});
