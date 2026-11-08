// npm test: what the bulk inputs panel shows and sends.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { BulkSheet } from "../../api/client.ts";
import { mixedNote, shown, toValues, typedKeys, withPreset } from "./bulkDraft.ts";

const sheet = {
  scans: 3,
  agreed: { external_diameter_in: 21.25, run_collapse: true, minimum_real_value_mm: null, pipe_type: "Main Tube" },
  mixed: { corrosion_rate_lml_mm_per_yr: 3, run_burst: 2 },
  without_inputs: [],
  presets: {},
  pipe_types: ["Main Tube", "Booster Line"],
} as unknown as BulkSheet;

test("an input shows what the scans share, or that it is mixed, until something is typed", () => {
  assert.equal(shown("external_diameter_in", sheet, {}), "21.25");
  assert.equal(shown("minimum_real_value_mm", sheet, {}), "");   // shared: none
  assert.equal(shown("corrosion_rate_lml_mm_per_yr", sheet, {}), "");
  assert.equal(mixedNote("corrosion_rate_lml_mm_per_yr", sheet, {}), "3 values");
  assert.equal(mixedNote("corrosion_rate_lml_mm_per_yr", sheet, { corrosion_rate_lml_mm_per_yr: "0.2" }), null);
  assert.equal(mixedNote("external_diameter_in", sheet, {}), null);
  assert.equal(shown("run_collapse", sheet, {}), true);
  assert.equal(shown("run_burst", sheet, { run_burst: false }), false);
});

test("only typed inputs are sent, parsed by their kind", () => {
  const { values, problems } = toValues({ corrosion_rate_lml_mm_per_yr: "0.25", minimum_real_value_mm: "", run_burst: true, pipe_type: "Booster Line", years_service: "x" });
  assert.deepEqual(values, { corrosion_rate_lml_mm_per_yr: 0.25, minimum_real_value_mm: null, run_burst: true, pipe_type: "Booster Line" });
  assert.deepEqual(problems, { years_service: "Needs a number" });
  assert.deepEqual(toValues({ global_window_points: "2.5" }).problems, { global_window_points: "Needs a whole number" });
});

test("a preset fills the inputs it holds over what was typed; what differs from the shared values is what changes", () => {
  const typed = withPreset({ years_service: "3", rsfa: "0.8" }, { inputs: { rsfa: 0.9, external_diameter_in: 21.25, not_an_input: 1 } });
  assert.deepEqual(typed, { years_service: "3", rsfa: "0.9", external_diameter_in: "21.25" });
  assert.deepEqual(typedKeys(typed, sheet), ["years_service", "rsfa"]);   // the diameter is shared already
  assert.deepEqual(typedKeys({ run_collapse: true, run_burst: false }, sheet), ["run_burst"]);
});
