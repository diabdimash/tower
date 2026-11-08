// npm test: what the results view says about an assessment's answer and what changed since.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { AssessmentResults, AssessmentState, CheckAnswer } from "../../api/client.ts";
import { chartRows, checkInSentence, describeChanged, levelText, olderEngine, shownValues, where, worst, years } from "./results.ts";

const limits = { red_below: 20, amber_below: 50 };

function answer(changes: Partial<CheckAnswer> = {}): CheckAnswer {
  return {
    check: "collapse", ran: true, remaining_life_years: 7, level: "red", position_mm: 2802.5, window_num: 20,
    window_count: 38, values: { safety_factor: 0.98534, mawpr_psi: 1966.757, tr: 21.2 }, sensitivity: null, ...changes,
  };
}

test("remaining life to 1 dp, and each level in the backend's limits", () => {
  assert.equal(years(7), "7.0 years");
  assert.equal(years(null), "–");
  assert.equal(levelText("red", limits), "Below 20 years");
  assert.equal(levelText("amber", limits), "Below 50 years");
  assert.equal(levelText("ok", { red_below: 10, amber_below: 30 }), "30 years or more");
});

test("each check's answer says where it falls, or why it has none", () => {
  assert.equal(where(answer()), "at 2,802.5 mm · window 20 of 38");
  assert.equal(where(answer({ ran: false })), "Not run");
  assert.equal(where(answer({ remaining_life_years: null, window_count: 0 })), "No windows to assess");
  assert.deepEqual(shownValues(answer()), [
    { label: "Safety factor", text: "0.985" },
    { label: "MAWPr", text: "1,966.8 psi" },
  ]);
  assert.deepEqual(shownValues(answer({ check: "burst", values: { rsf_min: 0.76, mawp_psi: null } })), [
    { label: "RSF min", text: "0.760" },
  ]);
});

test("a check named inside a sentence keeps CF in capitals", () => {
  assert.deepEqual(["collapse", "burst", "cf_bottom", "cf_top"].map(checkInSentence), ["collapse", "burst", "CF bottom", "CF top"]);
});

test("the worst check is the lowest that ran, the first on a tie", () => {
  const checks = [
    answer({ check: "collapse", remaining_life_years: 13 }),
    answer({ check: "burst", ran: false, remaining_life_years: null }),
    answer({ check: "cf_bottom", remaining_life_years: 7 }),
    answer({ check: "cf_top", remaining_life_years: 7 }),
  ];
  assert.equal(worst(checks)?.check, "cf_bottom");
  assert.equal(worst([answer({ remaining_life_years: null })]), null);
});

test("a stale assessment says what changed, in the inputs' own names", () => {
  assert.deepEqual(
    describeChanged({
      readings_was_version: 1, readings_now_version: 3, inputs_cleared: false,
      inputs: [{ key: "years_service", was: 9, now: 12 }, { key: "run_burst", was: true, now: false }],
    }),
    [
      "It was made from Readings v1; the scan's readings are now v3.",
      "2 inputs have changed since: Years in service 9 → 12; Burst on → off.",
    ],
  );
  assert.deepEqual(describeChanged({ readings_was_version: null, readings_now_version: null, inputs_cleared: true, inputs: [] }), [
    "The scan has no inputs now.",
  ]);
});

test("an older engine's assessment says so", () => {
  const state = { older_engine: true, engine_version: "1.0.7" } as AssessmentState;
  assert.equal(olderEngine(state, "2.0.0"), "Made by engine 1.0.7; this is 2.0.0. Assess again to see this engine's answer.");
  assert.equal(olderEngine({ ...state, older_engine: false }, "2.0.0"), null);
});

test("the chart's rows: each check's windows, and a CF check's sensitivity study when it has one", () => {
  const results = {
    checks: [{ check: "collapse", ran: true, window_count: 2 }, { check: "cf_bottom", ran: true, window_count: 2 }, { check: "cf_top", ran: true, window_count: 2 }],
    along: [
      { check: "collapse", window_num: [1, 2], position_mm: [60, 285], remaining_life_years: [20, null], level: ["amber", null] },
      { check: "cf_bottom", window_num: [1, 2], position_mm: [60, 285], remaining_life_years: [13, 10], level: ["red", "red"], sensitivity_years: [19, null] },
      { check: "cf_top", window_num: [1, 2], position_mm: [60, 285], remaining_life_years: [14, 15], level: ["red", "red"], sensitivity_years: [null, null] },
    ],
  } as unknown as AssessmentResults;
  const [collapse, bottom, top] = chartRows(results);
  assert.deepEqual(collapse?.points, [
    { window: 1, position: 60, years: 20, sensitivity: null },
    { window: 2, position: 285, years: null, sensitivity: null },
  ]);
  assert.equal(collapse?.sensitivity, false);
  assert.equal(bottom?.label, "CF bottom");
  assert.deepEqual(bottom?.points.map((p) => p.sensitivity), [19, null]);
  assert.equal(bottom?.sensitivity, true);
  assert.equal(top?.sensitivity, false);   // assessed before the study was kept per window: no line to draw
});
