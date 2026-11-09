// npm test: the crack sketch: drawn to scale where the engine puts the crack, and what can't be right said first.
import assert from "node:assert/strict";
import { test } from "node:test";

import { crackSketch } from "./sketchGeometry.ts";

const wall = 25.4;

test("to scale, the same both ways, the wall at least three walls long", () => {
  const s = crackSketch({ a: 5, twoC: 20, p: 0, wall, location: "EXT" });
  const scale = s.wall.w / (wall * 3);   // 2c x 1.5 = 30 < 76.2
  assert.ok(Math.abs(s.wall.h - wall * scale) < 1e-9);
  assert.ok(Math.abs(s.crack!.rx - 10 * scale) < 1e-9);
  assert.ok(Math.abs(s.crack!.ry - 5 * scale) < 1e-9);
  assert.deepEqual(s.problems, []);
  assert.equal(s.aOverB, 5 / wall);
  assert.equal(s.aOver2c, 0.25);
});

test("a long crack sets the length shown instead", () => {
  const s = crackSketch({ a: 5, twoC: 200, p: 0, wall, location: "EXT" });
  assert.ok(Math.abs(s.crack!.rx * 2 - s.wall.w / 1.5) < 1e-9);
});

test("surface cracks sit on their surface; an embedded one's a is its full height, p below the surface", () => {
  const ext = crackSketch({ a: 5, twoC: 20, p: 0, wall, location: "EXT" });
  assert.equal(ext.crack!.cy, ext.wall.y);
  const int = crackSketch({ a: 5, twoC: 20, p: 0, wall, location: "INT" });
  assert.equal(int.crack!.cy, int.wall.y + int.wall.h);
  assert.equal(int.bottom, "Inside");
  const emb = crackSketch({ a: 4, twoC: 20, p: 6, wall, location: "EMB" });
  const scale = emb.wall.h / wall;
  assert.ok(Math.abs(emb.crack!.cy - (emb.wall.y + 8 * scale)) < 1e-9);   // p + a/2
  assert.ok(Math.abs(emb.crack!.ry - 2 * scale) < 1e-9);
  assert.equal(crackSketch({ a: 4, twoC: 20, p: 6, wall, location: "EPL" }).top, "Surface");
});

test("what can't be right is said, as the engine's limits put it", () => {
  assert.match(crackSketch({ a: 30, twoC: 60, p: 0, wall, location: "INT" }).problems[0]!, /as deep as the wall/);
  assert.match(crackSketch({ a: 4, twoC: 20, p: 0, wall, location: "EMB" }).problems[0]!, /needs its embedment p/);
  assert.match(crackSketch({ a: 10, twoC: 20, p: 8, wall, location: "EMB" }).problems[0]!, /a \+ 2p \(26 mm\) must be less than the wall/);
  assert.deepEqual(crackSketch({ a: 10, twoC: 20, p: 7, wall, location: "EMB" }).problems, []);
  const empty = crackSketch({ a: NaN, twoC: 20, p: 0, wall, location: "EXT" });
  assert.equal(empty.crack, null);
  assert.deepEqual(empty.problems, ["The crack needs a depth a"]);
});
