import assert from "node:assert/strict";
import test from "node:test";

import { CHECKS, GROUPS } from "./inputFields.ts";
import { derived, placed, REPORTED_DERIVED, SIDE_GROUPS, USES } from "./inputLayout.ts";

test("every input on the screen is placed in the column exactly once", () => {
  const onScreen = GROUPS.flatMap((g) => g.fields.map((f) => f.key as string)).sort();
  const inColumn = placed().map(String);
  assert.deepEqual([...inColumn].sort(), onScreen);
  assert.equal(new Set(inColumn).size, inColumn.length);
});

test("every derived value is shown somewhere, and each input marked only by checks it can feed", () => {
  const shown = [...SIDE_GROUPS.flatMap((g) => g.derived ?? []), ...REPORTED_DERIVED].sort();
  assert.deepEqual(shown, GROUPS.flatMap((g) => g.derived ?? []).map((d) => d.key).sort());
  for (const key of shown) assert.ok(derived(key), key);
  for (const checks of Object.values(USES)) assert.ok(checks!.length > 0 && checks!.length < 4);
  assert.equal(CHECKS.length, 5);
});
