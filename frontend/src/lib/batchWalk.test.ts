// npm test: stepping through a batch's scans keeps the batch in the address and the table's order.
import assert from "node:assert/strict";
import { test } from "node:test";

import { backToBatch, keepOrder, keptOrder, place, screenPath, walkOf, withWalk } from "./batchWalk.ts";

test("the batch and its table's address go with the scan, and back", () => {
  const walk = { batchId: "b1", table: "?view=inputs&sort=lowest&show=red" };
  const path = withWalk("/scans/s1/assessment?view=results&assessment=a9", walk);
  assert.equal(path, "/scans/s1/assessment?view=results&assessment=a9&batch=b1&in=view%3Dinputs%26sort%3Dlowest%26show%3Dred");
  assert.deepEqual(walkOf(path.split("?")[1]!), walk);
  assert.equal(backToBatch(walk), "/batches/b1?view=inputs&sort=lowest&show=red");
  assert.equal(withWalk("/scans/s1", { batchId: "b1", table: "" }), "/scans/s1?batch=b1");
  assert.deepEqual(walkOf("batch=b1"), { batchId: "b1", table: "" });
  assert.equal(walkOf("view=results"), null);
  assert.equal(withWalk("/scans/s1", null), "/scans/s1");
});

test("stepping keeps to the same screen: results become the inputs for a scan never assessed", () => {
  assert.equal(screenPath("s2", "results", true), "/scans/s2/assessment?view=results");
  assert.equal(screenPath("s2", "results", false), "/scans/s2/assessment");
  assert.equal(screenPath("s2", "inputs", true), "/scans/s2/assessment");
  assert.equal(screenPath("s2", "readings", false), "/scans/s2");
});

test("a scan's place in the order, and its neighbours", () => {
  assert.deepEqual(place(["a", "b", "c"], "b"), { index: 1, total: 3, previous: "a", next: "c" });
  assert.deepEqual(place(["a", "b", "c"], "a"), { index: 0, total: 3, previous: null, next: "b" });
  assert.equal(place(["a", "b"], "z"), null);
});

test("the order is kept for the tab, and refused storage is no harm", () => {
  const store = new Map<string, string>();
  const storage = { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => void store.set(k, v) };
  const walk = { batchId: "b1", table: "?sort=lowest" };
  keepOrder(walk, ["c", "a", "b"], storage);
  assert.deepEqual(keptOrder(walk, storage), ["c", "a", "b"]);
  assert.equal(keptOrder({ batchId: "b1", table: "" }, storage), null);   // another table order is its own
  const refusing = { getItem: () => { throw new Error("denied"); }, setItem: () => { throw new Error("denied"); } };
  keepOrder(walk, ["a"], refusing);
  assert.equal(keptOrder(walk, refusing), null);
  store.set("tower:walk:b1:?sort=lowest", "not json");
  assert.equal(keptOrder(walk, storage), null);
});
