// npm test: pinning a batch adds it last; pinning it again takes it off.
import assert from "node:assert/strict";
import { test } from "node:test";

import { toggled } from "./pins.ts";

test("a pin is added last and taken off by a second press", () => {
  assert.deepEqual(toggled([], "a"), ["a"]);
  assert.deepEqual(toggled(["a"], "b"), ["a", "b"]);
  assert.deepEqual(toggled(["a", "b", "c"], "b"), ["a", "c"]);
});
