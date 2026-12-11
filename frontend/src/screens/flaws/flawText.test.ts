// npm test: how a flaw is said: its weld, histogram, state, failure and crack.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawRow } from "../../api/client.ts";
import { crackText, failureLabel, histogramText, stateWhy, weldText } from "./flawText.ts";

const histogram = { fingerprint: "h", source: "C:\\data\\Gulf 2024", source_name: "Gulf 2024", water_depth_ft: 3200, zone: "B", captured_at: "2026-11-01T00:00:00Z", bins: 40, cycles_per_year: 1e6 };

test("a weld, a histogram and a failure in words", () => {
  assert.equal(weldText({ weld_type: "B", crack_location: "EXT" }), "Pipe-pipe (B) · External");
  assert.equal(weldText({ weld_type: null, crack_location: null }), "–");
  assert.equal(histogramText(histogram as FlawRow["histogram"]), "3,200 ft · zone B · Gulf 2024");
  assert.equal(histogramText({ ...histogram, source_name: null, source: "D:\\hist\\GoM\\" } as FlawRow["histogram"]), "3,200 ft · zone B · GoM");
  assert.equal(failureLabel("FAD_EXCEEDED"), "FAD exceeded");
  assert.equal(failureLabel("SOMETHING_NEW"), "SOMETHING_NEW");
  assert.equal(failureLabel(null), "–");
});

test("why a flaw is in its state", () => {
  assert.equal(stateWhy({ state: "not_ready", why: ["no inputs yet", "no stress histogram chosen"] }), "No inputs yet; no stress histogram chosen");
  assert.equal(stateWhy({ state: "never", why: [] }), "Ready, never assessed");
  assert.equal(stateWhy({ state: "up_to_date", why: [] }), "");
  assert.equal(stateWhy({ state: "stale", why: ["inputs changed: initial_a_mm"] }), "Inputs changed: Depth (a)");   // the backend names inputs; the list says their labels
});

test("a crack in a few words", () => {
  assert.equal(crackText({ initial_a_mm: 1.6, initial_2c_mm: 4, embedment_p_mm: null }), "1.6 · 4.0 · –");
  assert.equal(crackText({ initial_a_mm: 1.6, initial_2c_mm: 4, embedment_p_mm: 5 }), "1.6 · 4.0 · 5.0");
  assert.equal(crackText({ initial_a_mm: null, initial_2c_mm: null, embedment_p_mm: null }), "–");
});
