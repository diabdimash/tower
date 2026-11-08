// npm test: a new batch's name, moving dragged scans, and the scan list's batch filter.
import assert from "node:assert/strict";
import { test } from "node:test";

import { defaultBatchName, filterParam, keeps, moveBefore, parseFilter } from "./batchNames.ts";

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

test("the batch filter keeps every scan, those in no batch, or one batch's, and lives in the address", () => {
  const scans = [{ batch_id: "x" }, { batch_id: null }, { batch_id: "y" }, {}];
  assert.equal(scans.filter((s) => keeps({ kind: "all" }, s)).length, 4);
  assert.equal(scans.filter((s) => keeps({ kind: "none" }, s)).length, 2);
  assert.deepEqual(scans.filter((s) => keeps({ kind: "batch", batchId: "y" }, s)), [{ batch_id: "y" }]);
  for (const f of [{ kind: "all" }, { kind: "none" }, { kind: "batch", batchId: "y" }] as const) {
    assert.deepEqual(parseFilter(filterParam(f)), f);
  }
});
