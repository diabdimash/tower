// npm test: the preset form's name, the inputs a preset holds, and its draft.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { Preset } from "../../api/client.ts";
import { copyOf, defaultName, formFrom, formOf, PRESET_INPUTS, shownName, toDraft } from "./presetForm.ts";

test("a preset is named as v1 named them until a name is typed", () => {
  assert.equal(defaultName("FT-H", "Main Tube", "Slick"), "FT-H - Main Tube (Slick)");
  assert.equal(defaultName(" HMF ", "Booster Line", " "), "HMF - Booster Line");
  assert.equal(defaultName("", "Booster Line", ""), "");
  const form = { ...formFrom({ pipe_type: "Main Tube" }), manufacturer: "FT-H" };
  assert.equal(shownName(form), "FT-H - Main Tube");
  assert.equal(shownName({ ...form, name: "Mine", nameTyped: true }), "Mine");
});

test("from a scan's inputs, the usual inputs are held and the job's are not", () => {
  const form = formFrom({ pipe_type: "Main Tube", external_diameter_in: 21.25, years_service: 9, water_depth_ft: 6000, run_burst: false, minimum_real_value_mm: null });
  assert.deepEqual(Object.keys(form.held).sort(), ["external_diameter_in"]);   // never the rate, years or pipe type
  assert.equal(form.values.water_depth_ft, "6000");   // shown, so it can be ticked
  assert.equal(form.values.run_burst, false);
  assert.ok(!PRESET_INPUTS.includes("water_depth_ft") && !PRESET_INPUTS.includes("run_burst"));
});

test("the draft sends only the inputs held, parsed, or says what is missing", () => {
  const form = { ...formFrom({ pipe_type: "Main Tube", external_diameter_in: 21.25, rsfa: 0.9, run_burst: false }), manufacturer: "FT-H", jointType: "Slick" };
  const ok = toDraft({ ...form, held: { ...form.held, run_burst: true } });
  assert.ok("draft" in ok);
  assert.deepEqual(ok.draft, {
    name: "FT-H - Main Tube (Slick)", description: null, manufacturer: "FT-H", pipe_type: "Main Tube", joint_type: "Slick",
    inputs: { external_diameter_in: 21.25, rsfa: 0.9, run_burst: false },
  });
  const bad = toDraft({ ...form, manufacturer: "", values: { ...form.values, rsfa: "nine" } });
  assert.ok("problems" in bad);
  assert.deepEqual(bad.problems, { rsfa: "Needs a number", name: "Needs a name", manufacturer: "Needs the riser model it is for" });
  assert.deepEqual(toDraft({ ...form, held: {} }), { problems: { inputs: "Hold at least one input" } });
});

test("editing a preset holds exactly what it holds", () => {
  const preset = { id: "p", name: "FT-H - Booster Line", manufacturer: "FT-H", pipe_type: "Booster Line", joint_type: null, description: null, inputs: { rsfa: 0.9, run_cf_sensitivity: true }, created_at: "" } as unknown as Preset;
  const form = formOf(preset);
  assert.deepEqual(form.held, { rsfa: true, run_cf_sensitivity: true });
  assert.ok(form.nameTyped && form.values.rsfa === "0.9" && form.values.run_cf_sensitivity === true);
});

test("a new preset copied from another takes its values under the riser model, pipe and joint given", () => {
  const preset = { id: "p", name: "FT-H - Choke/Kill Line", manufacturer: "FT-H", pipe_type: "Choke/Kill Line", joint_type: null, description: "x", inputs: { pipe_type: "Choke/Kill Line", nominal_wall_in: 1, years_service: 9 }, created_at: "" } as unknown as Preset;
  const form = copyOf(preset, { manufacturer: "Merton" });
  assert.equal(shownName(form), "Merton - Choke/Kill Line");
  assert.deepEqual(form.held, { nominal_wall_in: true });
  assert.equal(form.description, "");
});
