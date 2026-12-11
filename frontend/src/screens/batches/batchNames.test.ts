// npm test: a new batch's name and moving dragged scans.
import assert from "node:assert/strict";
import { test } from "node:test";

import { defaultBatchName, moveBefore } from "./batchNames.ts";

test("a new batch is named as v1 named them", () => {
  assert.equal(defaultBatchName(new Date(2026, 10, 7, 9, 5)), "Batch 2026-11-07 09:05");
});

test("dragged scans go before the one dropped on, keeping their own order", () => {
  const ids = ["a", "b", "c", "d", "e"];
  assert.deepEqual(moveBefore(ids, ["d"], "b"), ["a", "d", "b", "c", "e"]);
  assert.deepEqual(moveBefore(ids, ["e", "b"], "a"), ["b", "e", "a", "c", "d"]);   // the batch's order, not the click order
  assert.deepEqual(moveBefore(ids, ["a"], null), ["b", "c", "d", "e", "a"]);
  assert.deepEqual(moveBefore(ids, ["b", "c"], "c"), ids);   // onto itself
});
