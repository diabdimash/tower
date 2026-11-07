// npm test: typing inputs ahead of saving them, against server answers shaped as the API's.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import type { AssessmentInputs } from "../../api/client.ts";
import { FIELDS, KINDS, NOT_SHOWN } from "./inputFields.ts";
import { InputsDraft, parseInput } from "./inputsDraft.ts";

const SAVED = { nominal_wall_in: 1, years_service: 9, minimum_real_value_mm: null, run_burst: true, pipe_type: "Main Tube",
  global_window_points: 30 } as unknown as AssessmentInputs;

function draft() {
  return new InputsDraft(SAVED, KINDS);
}

function saved(changes: Partial<Record<keyof AssessmentInputs, unknown>>): AssessmentInputs {
  return { ...SAVED, ...changes } as AssessmentInputs;
}

test("a typed value is sent alone and settles into the saved inputs", () => {
  const d = draft();
  d.set("years_service", "12.5");
  assert.equal(d.text("years_service"), "12.5");
  assert.deepEqual(d.stateOf("years_service"), { state: "unsaved" });
  assert.deepEqual(d.takeChange(), { values: { years_service: 12.5 } });
  assert.deepEqual(d.stateOf("years_service"), { state: "saving" });
  assert.equal(d.takeChange(), null); // one save at a time
  d.settle(saved({ years_service: 12.5 }));
  assert.deepEqual(d.stateOf("years_service"), { state: "saved" });
  assert.equal(d.text("years_service"), "12.5");
  assert.equal(d.unsavedCount, 0);
});

test("text that can't be a value is refused here and never sent", () => {
  const d = draft();
  d.set("nominal_wall_in", "0.9x");
  d.set("global_window_points", "30.5");
  d.set("years_service", "");
  assert.deepEqual(d.stateOf("nominal_wall_in"), { state: "refused", why: "Needs a number" });
  assert.deepEqual(d.stateOf("global_window_points"), { state: "refused", why: "Needs a whole number" });
  assert.deepEqual(d.stateOf("years_service"), { state: "refused", why: "Needs a value" });
  assert.equal(d.takeChange(), null);
  assert.equal(d.text("nominal_wall_in"), "0.9x"); // still there to correct
  d.set("nominal_wall_in", "0.9");
  assert.deepEqual(d.takeChange(), { values: { nominal_wall_in: 0.9 } });
});

test("an optional value can be emptied to none", () => {
  const d = draft();
  d.set("minimum_real_value_mm", "5");
  d.takeChange();
  d.settle(saved({ minimum_real_value_mm: 5 }));
  d.set("minimum_real_value_mm", " ");
  assert.deepEqual(d.takeChange(), { values: { minimum_real_value_mm: null } });
});

test("a value the server refuses keeps its reason; the others sent with it go again", () => {
  const d = draft();
  d.set("years_service", "12");
  d.set("nominal_wall_in", "11");
  d.takeChange();
  d.rejected({ nominal_wall_in: "must be less than half the external diameter" });
  assert.deepEqual(d.stateOf("nominal_wall_in"), { state: "refused", why: "must be less than half the external diameter" });
  assert.equal(d.text("nominal_wall_in"), "11");
  assert.deepEqual(d.takeChange(), { values: { years_service: 12 } });
  d.settle(saved({ years_service: 12 }));
  assert.equal(d.text("nominal_wall_in"), "11"); // still refused, still shown
  assert.equal(d.refusedCount, 1);
  d.set("nominal_wall_in", "0.9");
  assert.equal(d.refusedCount, 0);
  assert.deepEqual(d.takeChange(), { values: { nominal_wall_in: 0.9 } });
});

test("a failed save puts its values back, unless typed over since", () => {
  const d = draft();
  d.set("years_service", "12");
  d.set("run_burst", false);
  d.takeChange();
  d.set("years_service", "13"); // typed while the save was on its way
  d.failed();
  assert.deepEqual(d.takeChange(), { values: { years_service: 13, run_burst: false } });
});

test("typing back to the value being saved sends nothing more; back to the old one sends it", () => {
  const d = draft();
  d.set("years_service", "12");
  d.takeChange();
  d.set("years_service", "12.0");
  assert.equal(d.unsavedCount, 1); // just the one in flight
  d.set("years_service", "9");
  d.settle(saved({ years_service: 12 }));
  assert.deepEqual(d.takeChange(), { values: { years_service: 9 } });
});

test("inputs saved elsewhere show in boxes not being edited, and boxes being edited keep theirs", () => {
  const d = draft();
  d.set("years_service", "12");
  d.takeChange();
  d.set("nominal_wall_in", "0.95");
  d.settle(saved({ years_service: 12, water_depth_ft: 6000, nominal_wall_in: 1.1 }));
  assert.equal(d.text("water_depth_ft"), "6000");
  assert.equal(d.text("nominal_wall_in"), "0.95");
  assert.deepEqual(d.takeChange(), { values: { nominal_wall_in: 0.95 } });
});

test("a choice and a check are values, not text", () => {
  const d = draft();
  d.set("pipe_type", "Booster Line");
  d.set("run_burst", false);
  assert.equal(d.value("run_burst"), false);
  assert.deepEqual(d.takeChange(), { values: { pipe_type: "Booster Line", run_burst: false } });
});

test("numbers parse as an input field takes them", () => {
  assert.deepEqual(parseInput(" 1e3 ", "number"), { value: 1000 });
  assert.deepEqual(parseInput("-0.5", "number"), { value: -0.5 });
  assert.deepEqual(parseInput("Infinity", "number"), { why: "Needs a number" });
  assert.deepEqual(parseInput("", "optional"), { value: null });
});

test("every input is on the screen or listed as not shown", () => {
  const schema = JSON.parse(readFileSync(new URL("../../api/openapi.json", import.meta.url), "utf-8"));
  const inputs = Object.keys(schema.components.schemas.AssessmentInputs.properties).sort();
  const shown = FIELDS.map((f) => f.key as string);
  assert.equal(new Set(shown).size, shown.length, "an input is on the screen twice");
  assert.deepEqual([...shown, ...NOT_SHOWN].sort(), inputs);
});
