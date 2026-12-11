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

const V1 = ["preset", "internal_diameter_in", "external_diameter_in", "nominal_wall_in", "corrosion_rate_lml_mm_per_yr", "minimum_real_value_mm", "years_service", "s_mm"];

test("v1's columns by default; asked, the other inputs that differ after them, the checks as one", () => {
  const rows = [row(1, {}), row(2, { corrosion_rate_lml_mm_per_yr: 0.747 }), row(3, { yield_capacity_psi: 65000, run_cf_sensitivity: true }), row(4, null)];
  assert.deepEqual(inputsView(rows).columns.map((c) => c.key), V1);   // by default, v1's alone
  assert.equal(inputsView(rows).differing, 2);
  const view = inputsView(rows, "differ");
  assert.deepEqual(view.columns.map((c) => c.key), [...V1, "yield_capacity_psi", "run_collapse"]);
  assert.deepEqual(view.columns.slice(0, 4).map((c) => c.label), ["Preset", "ID", "OD", "Wall"]);
  assert.equal(view.columns.find((c) => c.key === "corrosion_rate_lml_mm_per_yr")!.spread, "2 values");
  assert.equal(view.columns.find((c) => c.key === "internal_diameter_in")!.spread, "same");   // shown though all agree
  assert.equal(view.columns.find((c) => c.key === "run_collapse")!.spread, "2 sets");
  assert.equal(view.columns[0]!.value(rows[0]!, undefined), "P1");
  assert.equal(view.without, 1);
  assert.ok(view.same.some((s) => s.text === "pipe type Booster Line"));
  assert.ok(!view.same.some((s) => s.key === "corrosion_rate_lml_mm_per_yr" || s.key === "internal_diameter_in"));
});

test("every input shown has a column when all are asked for, v1's first, then those that differ", () => {
  const rows = [row(1, {}), row(2, { yield_capacity_psi: 65000 }, "p2")];
  const all = inputsView(rows, "all");
  assert.deepEqual(all.columns.slice(0, V1.length + 1).map((c) => c.key), [...V1, "yield_capacity_psi"]);
  assert.equal(all.columns[0]!.spread, "2 presets");
  const keys = all.columns.flatMap((c) => c.keys ?? []);
  // and the internal diameter, worked out from OD and wall: shown in v1's columns, never typed
  assert.deepEqual([...keys].sort(), [...SHOWN_INPUTS, "internal_diameter_in"].sort());
  assert.ok(!SHOWN_INPUTS.includes("internal_diameter_in"));
  assert.equal(new Set(keys).size, keys.length);
  assert.deepEqual(all.same, []);
});

test("what an input feeds, the checks a scan runs and the values now are said in words", () => {
  assert.equal(feeds("corrosion_rate_lml_mm_per_yr"), "It feeds every check.");
  assert.equal(feeds("yield_capacity_psi"), "It feeds Collapse and Burst.");
  assert.equal(feeds("water_depth_ft"), "It is only reported; no check reads it.");
  // the workbook's scratch cells are nobody's to type
  for (const key of ["loss_mm", "internal_design_pressure_psi", "bending_mx_ft_kips"] as const) assert.ok(!SHOWN_INPUTS.includes(key), key);
  assert.equal(checksText(row(1, { run_burst: false })), "Collapse, CF bottom, CF top");
  assert.equal(checksText(row(1, { run_cf_sensitivity: true })), "all 4 + sensitivity");
  const rows = [row(1, {}), row(2, { corrosion_rate_lml_mm_per_yr: 0.747 }), row(3, { corrosion_rate_lml_mm_per_yr: 0.231 })];
  assert.equal(nowText(rows, "corrosion_rate_lml_mm_per_yr"), "3 values, 0.231 to 0.747 mm/yr.");
  assert.equal(nowText(rows, "yield_capacity_psi"), "All 80,000 psi.");
});
