// npm test: which window is open, and how its results and tables read.
import assert from "node:assert/strict";
import { test } from "node:test";

import { cell, columnsFor, formatWindow, header, iterations, lowestFirst, neighbours, parseWindow, TABLES, windowValues } from "./windows.ts";

const along = { check: "collapse", window_num: [1, 2, 3, 4], position_mm: [95, 237.5, 380, 522.5], remaining_life_years: [17, 8, null, 8],
  level: ["red" as const, "red" as const, null, "red" as const] };

test("the open window is kept in the address as check-number", () => {
  assert.deepEqual(parseWindow("cf_bottom-12"), { check: "cf_bottom", window: 12 });
  assert.equal(formatWindow({ check: "cf_top", window: 3 }), "cf_top-3");
  for (const bad of [null, "", "cf_bottom", "sideways-2", "burst-0", "burst-1.5", "burst-x"]) assert.equal(parseWindow(bad), null);
});

test("windows step along the scan, and list lowest remaining life first", () => {
  assert.deepEqual(neighbours(along, 1), { previous: null, next: 2 });
  assert.deepEqual(neighbours(along, 3), { previous: 2, next: 4 });
  assert.deepEqual(neighbours(along, 4), { previous: 3, next: null });
  assert.deepEqual(neighbours(undefined, 4), { previous: null, next: null });
  assert.deepEqual(lowestFirst(along).map((w) => w.window), [2, 4, 1, 3]);
});

test("table cells: whole numbers stay whole, units go in the header", () => {
  assert.equal(cell(3, "int"), "3");
  assert.equal(cell(4456.0064, "1"), "4,456.0");
  assert.equal(cell(0.76243, "3"), "0.762");
  assert.equal(cell(null, "3"), "–");
  assert.equal(cell(Number.NaN, "3"), "–");
  assert.equal(cell("Not OK", "text"), "Not OK");
  const [progression] = TABLES.collapse;
  assert.ok(progression);
  const cols = columnsFor(progression, [{ year: 0, mawpr: 2924.2, safety_factor: 1.465, extra_key: 2 }]);
  assert.deepEqual(cols.map(header), ["Year", "MAWPr (psi)", "Safety factor", "extra_key"]);
});

test("the sensitivity study by iteration", () => {
  const rows = [
    { iteration: 0, loss_mm: 2.87, year: 0, maximum_stress: 360.9, safety_factor: 1.36, remaining_life: 15 },
    { iteration: 0, loss_mm: 2.87, year: 1, maximum_stress: 380.2, safety_factor: 1.2, remaining_life: 15 },
    { iteration: 1, loss_mm: 3.1, year: 0, maximum_stress: 390, safety_factor: 1.1, remaining_life: 12 },
  ];
  const [first, second] = iterations(rows);
  assert.deepEqual(
    { ...first, years: first?.years.length },
    { iteration: 1, loss_mm: 2.87, remaining_life: 15, max_stress: 380.2, final_safety_factor: 1.2, years: 2 },
  );
  assert.equal(second?.iteration, 2);
});

test("a window's results with units, the ones it has", () => {
  assert.deepEqual(windowValues("collapse", { safety_factor: 0.98535, mawpr_psi: 1966.76, weakest_allowable_psi: 1880.44, weakest_point_mm: 547.8, loss: 4.1354, tr: null }), [
    { label: "Safety factor", text: "0.985" },
    { label: "MAWPr", text: "1,966.8 psi" },
    { label: "Weakest point's allowable", text: "1,880.4 psi" },
    { label: "Weakest point at", text: "547.8 mm" },
    { label: "Metal loss", text: "4.135 mm" },
  ]);
  assert.deepEqual(windowValues("burst", { rsf_min: 0.694, rsf_min_from_mm: 273.9, rsf_min_to_mm: 722.1 }).map((v) => v.text), ["0.694", "273.9 mm", "722.1 mm"]);
});
