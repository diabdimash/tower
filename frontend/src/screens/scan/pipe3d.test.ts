// npm test: the 3D view's geometry.
import assert from "node:assert/strict";
import { test } from "node:test";

import { cellRadii, cellUnderRay, pipeSurface, rowSpacing, sectionAround, thinnestIn } from "./pipe3d.ts";

const sizes = { innerRadiusMm: 100, nominalMm: 20, spacingMm: 10 };

test("a section is about the length asked for, centred, and kept inside the scan", () => {
  assert.deepEqual(sectionAround(1000, 500, 1000, 10), { first: 450, end: 550 });
  assert.deepEqual(sectionAround(1000, 10, 1000, 10), { first: 0, end: 100 });
  assert.deepEqual(sectionAround(1000, 990, 1000, 10), { first: 900, end: 1000 });
  assert.deepEqual(sectionAround(40, 20, 1000, 10), { first: 0, end: 40 });   // shorter than asked: the whole scan
});

test("a cell is as thick as its reading, the loss scaled and taken off the side asked for; excluded at nominal", () => {
  assert.deepEqual(cellRadii(20, 12, sizes, 1, "outside"), [100, 120]);
  assert.deepEqual(cellRadii(18, 12, sizes, 1, "outside"), [100, 118]);
  assert.deepEqual(cellRadii(18, 12, sizes, 5, "outside"), [100, 110]);   // 2 mm lost, shown as 10
  assert.deepEqual(cellRadii(18, 12, sizes, 5, "inside"), [110, 120]);    // the bore steps out instead
  assert.deepEqual(cellRadii(5, 10, sizes, 20, "outside"), [100, 101]);   // never under 5% of the wall
  assert.deepEqual(cellRadii(3, 2, sizes, 10, "inside"), [100, 120]);     // excluded
  assert.deepEqual(cellRadii(NaN, 12, sizes, 10, "outside"), [100, 120]);
});

test("the thinnest valid reading in a section", () => {
  const values = [20, 19, 18, 1, 17, 20];          // 3 rows of 2
  const codes = [12, 12, 11, 2, 11, 12];           // the 1 mm reading is excluded
  assert.deepEqual(thinnestIn(values, codes, 2, { first: 0, end: 3 }), [2, 0]);
  assert.deepEqual(thinnestIn(values, codes, 2, { first: 0, end: 1 }), [0, 1]);
  assert.equal(thinnestIn(values, [1, 1, 1, 1, 1, 1], 2, { first: 0, end: 3 }), null);
});

test("each cell is a block with an outer and an inner face, walls where neighbours differ, the wall's thickness at the ends", () => {
  const values = [20, 20, 20, 20, 10, 20, 20, 20];   // 2 rows of 4; one thin reading
  const codes = values.map(() => 12);
  for (const side of ["outside", "inside"] as const) {
    const s = pipeSurface(values, codes, 4, { first: 0, end: 2 }, sizes, 1, side);
    const radiusAt = (quad: number, corner: number) => Math.hypot(s.positions[quad * 12 + corner * 3 + 1]!, s.positions[quad * 12 + corner * 3 + 2]!);
    const flatAt = (cell: number, r: number) => Array.from({ length: s.quads }, (_, q) => q).some((q) => s.quadCell[q] === cell && [0, 1, 2, 3].every((k) => Math.abs(radiusAt(q, k) - r) < 1e-4));
    // The thin cell (1,0). Outside: its outer face at 110 and the bore round at 100.
    // Inside: the bore at 110 and the outside round at 120.
    assert.ok(flatAt(4, side === "outside" ? 110 : 110));
    assert.ok(flatAt(4, side === "outside" ? 100 : 120));
    // walls only on the loss's side: the thin cell differs from 3 neighbours
    assert.equal(s.quads - 2 * s.cells - 2 * 4, 3);
    assert.equal(s.full, true);
    assert.equal(s.indices.length, s.quads * 6);
  }
});

test("very large sections are drawn as the loss's face only", () => {
  const cols = 600;
  const rows = 500;   // 300,000 cells
  const values = new Float64Array(rows * cols).map((_, i) => 20 + (i % 3));
  const s = pipeSurface(values, new Uint8Array(rows * cols).fill(12), cols, { first: 0, end: rows }, sizes, 10);
  assert.equal(s.full, false);
  assert.equal(s.quads, rows * cols + 2 * cols);
});

test("rows are as far apart as the scan's own positions say, else as the inputs' s", () => {
  assert.deepEqual(rowSpacing(["0.0 mm", "9.5 mm", "19.0 mm", "28.5 mm", "nan"], 24.9), { mm: 9.5, fromScan: true });
  assert.deepEqual(rowSpacing(["0", "10", "20", "40", "50"], 6), { mm: 10, fromScan: true });   // a gap: the median step
  assert.deepEqual(rowSpacing(["A1", "A2", "A3"], 6), { mm: 6, fromScan: false });
});

test("the cell under a ray is found where it crosses the wall, without testing triangles", () => {
  const values = Array.from({ length: 10 * 8 }, () => 20);   // 10 rows of 8 round, 100 mm long
  const s = pipeSurface(values, values.map(() => 12), 8, { first: 0, end: 10 }, sizes, 1);
  // looking straight down at the top (+y, angle 0) at x = -45 mm: row 0, col 0
  assert.equal(cellUnderRay([-45, 500, 0.01], [0, -1, 0], s), 0);
  // from +z at x = 22: row 7, the column at a quarter turn (col 2)
  assert.equal(cellUnderRay([22, -0.01, 500], [0, 0, -1], s), 7 * 8 + 2);
  // past the end, or missing the pipe
  assert.equal(cellUnderRay([80, 500, 0], [0, -1, 0], s), null);
  assert.equal(cellUnderRay([0, 500, 500], [0, 1, 0], s), null);
  // from inside the bore, looking up at the top: the far side of the bore, row 5 col 0
  assert.equal(cellUnderRay([5, 0, 0.01], [0, 1, 0], s), 5 * 8 + 0);
  // in through the open end, along the pipe and slightly up: it meets the bore inside
  const end = cellUnderRay([-120, 0, 0.01], [1, 0.9, 0], s);
  assert.ok(end !== null && end % 8 === 0);
});

test("a large scan's surface is built quickly", () => {
  const rows = 2842;
  const cols = 164;   // 466,088 readings, as the largest dense scan in v1's data
  const values = new Float64Array(rows * cols).fill(20);
  const codes = new Uint8Array(rows * cols).fill(12);
  const start = performance.now();
  const s = pipeSurface(values, codes, cols, { first: 0, end: rows }, sizes, 10);
  const ms = performance.now() - start;
  assert.equal(s.cells, rows * cols);
  assert.ok(ms < 1500, `${ms.toFixed(0)} ms`);
});
