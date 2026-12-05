// npm test: the 3D view's geometry.
import assert from "node:assert/strict";
import { test } from "node:test";

import { cellRadius, cellUnderRay, pipeSurface, rowSpacing, sectionAround, thinnestIn } from "./pipe3d.ts";

const sizes = { innerRadiusMm: 100, nominalMm: 20, spacingMm: 10 };

test("a section is about the length asked for, centred, and kept inside the scan", () => {
  assert.deepEqual(sectionAround(1000, 500, 1000, 10), { first: 450, end: 550 });
  assert.deepEqual(sectionAround(1000, 10, 1000, 10), { first: 0, end: 100 });
  assert.deepEqual(sectionAround(1000, 990, 1000, 10), { first: 900, end: 1000 });
  assert.deepEqual(sectionAround(40, 20, 1000, 10), { first: 0, end: 40 });   // shorter than asked: the whole scan
});

test("a cell sits out by its reading, the loss scaled, never through the inner wall; excluded at nominal", () => {
  assert.equal(cellRadius(20, 12, sizes, 1), 120);
  assert.equal(cellRadius(18, 12, sizes, 1), 118);
  assert.equal(cellRadius(18, 12, sizes, 5), 110);    // 2 mm lost, shown as 10
  assert.equal(cellRadius(5, 10, sizes, 20), 101);    // would go through: kept just outside the inner wall
  assert.equal(cellRadius(3, 2, sizes, 10), 120);     // excluded
  assert.equal(cellRadius(NaN, 12, sizes, 10), 120);
});

test("the thinnest valid reading in a section", () => {
  const values = [20, 19, 18, 1, 17, 20];          // 3 rows of 2
  const codes = [12, 12, 11, 2, 11, 12];           // the 1 mm reading is excluded
  assert.deepEqual(thinnestIn(values, codes, 2, { first: 0, end: 3 }), [2, 0]);
  assert.deepEqual(thinnestIn(values, codes, 2, { first: 0, end: 1 }), [0, 1]);
  assert.equal(thinnestIn(values, [1, 1, 1, 1, 1, 1], 2, { first: 0, end: 3 }), null);
});

test("each cell is a flat block at its own radius, walls where neighbours differ, the wall's thickness at the ends", () => {
  const values = [20, 20, 20, 20, 10, 20, 20, 20];   // 2 rows of 4; one thin reading
  const codes = values.map(() => 12);
  const s = pipeSurface(values, codes, 4, { first: 0, end: 2 }, sizes, 1);
  const radiusAt = (quad: number, corner: number) => Math.hypot(s.positions[quad * 12 + corner * 3 + 1]!, s.positions[quad * 12 + corner * 3 + 2]!);
  // the thin cell (1,0)'s top: all four corners at 110
  const top = Array.from({ length: s.quads }, (_, q) => q).find((q) => s.quadCell[q] === 4 && [0, 1, 2, 3].every((k) => Math.abs(radiusAt(q, k) - 110) < 1e-4))!;
  assert.ok(top !== undefined);
  // walls: the thin cell differs from 3 neighbours (round both ways, along one way), each wall the higher cell's colour
  const walls = s.quads - s.cells - 2 * 4;
  assert.equal(walls, 3);
  assert.equal(s.walls, true);
  assert.equal(s.lengthMm, 20);
  assert.equal(s.indices.length, s.quads * 6);
  // the ends: from the inner wall (100) to the cell
  const ends = Array.from({ length: s.quads }, (_, q) => q).filter((q) => Math.abs(radiusAt(q, 0) - 100) < 1e-4);
  assert.equal(ends.length, 8);
});

test("very large sections are drawn as tops only", () => {
  const cols = 600;
  const rows = 500;   // 300,000 cells
  const values = new Float64Array(rows * cols).map((_, i) => 20 + (i % 3));
  const s = pipeSurface(values, new Uint8Array(rows * cols).fill(12), cols, { first: 0, end: rows }, sizes, 10);
  assert.equal(s.walls, false);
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
