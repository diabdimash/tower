// npm test: the fatigue preset form: what a new one holds, and the draft sent.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FatiguePreset } from "../../api/client.ts";
import { copyOf, environmentOf, formFrom, formOf, PRESET_INPUTS, toDraft } from "./presetForm.ts";

const flaw = {
  outer_diameter_mm: 546.1, wall_thickness_mm: 25.4, environment: "MARINE", in_weld: true, bs7910_version: 2015, design_yield_mpa: null,
  weld_type: "A", crack_location: "EMB", initial_a_mm: 2, initial_2c_mm: 12, embedment_p_mm: 7.1,
};

test("from a flaw: everything but the crack itself is held", () => {
  const form = formFrom(flaw);
  assert.ok(!PRESET_INPUTS.includes("initial_a_mm") && !PRESET_INPUTS.includes("weld_type") && PRESET_INPUTS.includes("wall_thickness_mm"));
  assert.deepEqual(Object.keys(form.held).sort(), ["bs7910_version", "design_yield_mpa", "environment", "in_weld", "outer_diameter_mm", "wall_thickness_mm"]);
  assert.equal(form.values.initial_a_mm, "2");   // shown, not held
  assert.equal(form.values.in_weld, true);
});

test("the draft sends what is held, each as its own type", () => {
  const form = { ...formFrom(flaw), name: " Gulf X80 ", waterDepth: "5000" };
  const out = toDraft(form);
  assert.ok("draft" in out);
  assert.deepEqual(out.draft, {
    name: "Gulf X80", description: null, water_depth_ft: 5000,
    inputs: { outer_diameter_mm: 546.1, wall_thickness_mm: 25.4, environment: "MARINE", in_weld: true, bs7910_version: 2015, design_yield_mpa: null },
  });
});

test("what is wrong is said at its place", () => {
  const form = formFrom(flaw);
  form.values.wall_thickness_mm = "thick";
  form.waterDepth = "-3";
  const out = toDraft(form);
  assert.ok("problems" in out);
  assert.deepEqual(out.problems, { wall_thickness_mm: "Needs a number", water_depth_ft: "A depth in feet, more than 0, or empty", name: "Needs a name" });
  const empty = toDraft({ ...formFrom({}), name: "x" });
  assert.ok("problems" in empty && empty.problems.inputs === "Hold at least one input");
});

test("editing: the preset's inputs held, its depth shown", () => {
  const preset: FatiguePreset = { id: "p", name: "Std", description: "d", inputs: { max_years: 40, environment: "AIR" }, water_depth_ft: 3000, created_at: "" };
  const form = formOf(preset);
  assert.deepEqual(form.held, { max_years: true, environment: true });
  assert.equal(form.waterDepth, "3000");
  const out = toDraft(form);
  assert.ok("draft" in out && out.draft.inputs.max_years === 40 && out.draft.water_depth_ft === 3000);
});

test("presets are grouped by environment, and a new one copies another's values or starts in an environment", () => {
  assert.equal(environmentOf({ environment: "MARINE", cathodic_protection: "-1100" }), "MARINE|-1100");
  assert.equal(environmentOf({ environment: "AIR", cathodic_protection: "-850" }), "AIR");
  assert.equal(environmentOf({ outer_diameter_mm: 500 }), "");
  const preset = { id: "p", name: "Gulf", description: "d", inputs: { outer_diameter_mm: 500, environment: "AIR" }, water_depth_ft: 3000 } as unknown as FatiguePreset;
  const copy = copyOf(preset);
  assert.equal(copy.name, "Gulf (copy)");
  assert.deepEqual(copy.held, { outer_diameter_mm: true, environment: true });
  assert.equal(copy.waterDepth, "3000");
  const fresh = copyOf(null, "MARINE|-850");
  assert.deepEqual(fresh.held, { environment: true, cathodic_protection: true });
  assert.deepEqual(fresh.values, { environment: "MARINE", cathodic_protection: "-850" });
});
