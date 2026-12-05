// npm test: a window's rows, as the engine slices them.
import assert from "node:assert/strict";
import { test } from "node:test";

import { windowRows } from "./windowRows.ts";

test("windows start after the skipped rows, a step apart", () => {
  const usual = { width: 30, step: 15, offset: 10 };
  assert.deepEqual(windowRows(2917, usual, 1), [10, 40]);
  assert.deepEqual(windowRows(2917, usual, 73), [10 + 72 * 15, 10 + 72 * 15 + 30]);
  assert.equal(windowRows(2917, usual, 0), null);
  assert.equal(windowRows(2917, usual, 193), null);   // (2917 - 10 - 30) / 15 + 1 = 192 windows
  assert.deepEqual(windowRows(2917, usual, 192), [10 + 191 * 15, 10 + 191 * 15 + 30]);
});

test("a skip that leaves no rows is ignored, a window is at most the scan, a step of 0 is half a window", () => {
  assert.deepEqual(windowRows(20, { width: 30, step: 15, offset: 25 }, 1), [0, 20]);
  assert.deepEqual(windowRows(100, { width: 30, step: 0, offset: 0 }, 2), [15, 45]);
  assert.equal(windowRows(0, { width: 30, step: 15, offset: 0 }, 1), null);
});
