// npm test: the editor's undo/redo, saving and conflicts, against server answers shaped as the API's.
import assert from "node:assert/strict";
import { test } from "node:test";

import { EditSession, pasteChanges, parseReading, type EditOutcome } from "./editSession.ts";

const N_COLS = 3;

function session() {
  // 2 x 3: [24, 25, 26 / 27, NaN, 29]
  return new EditSession(new Float64Array([24, 25, 26, 27, NaN, 29]), N_COLS, "v1", 1);
}

function scan(fingerprint: string, version: number) {
  return { id: "s", name: "s", n_rows: 2, n_cols: N_COLS, fingerprint, version, created_at: "2026-11-07T00:00:00Z" };
}

function saved(fingerprint: string, version: number, others: EditOutcome["others"] = []): EditOutcome {
  return { outcome: "saved", scan: scan(fingerprint, version), others, conflicts: [], reload: false };
}

test("an edit shows at once, is unsaved, and goes in the next batch", () => {
  const s = session();
  assert.deepEqual(s.edit([{ index: 4, value: 28 }]), [4]);
  assert.equal(s.values[4], 28);
  assert.equal(s.stateOf(4), "unsaved");
  assert.equal(s.unsavedCount, 1);
  assert.deepEqual(s.takeBatch(), { base: "v1", cells: [{ row: 1, col: 1, value: 28 }] });
  assert.equal(s.takeBatch(), null, "one save at a time");
  assert.equal(s.stateOf(4), "unsaved", "still unsaved while it is being sent");

  s.settle(saved("v2", 2));
  assert.equal(s.stateOf(4), null);
  assert.equal(s.unsavedCount, 0);
  assert.equal(s.base, "v2");
  assert.equal(s.version, 2);
});

test("clearing a reading sends null, and edits to a value already there are skipped", () => {
  const s = session();
  assert.deepEqual(s.edit([{ index: 0, value: 24 }]), []);
  assert.equal(s.canUndo, false);
  s.edit([{ index: 0, value: NaN }]);
  assert.deepEqual(s.takeBatch()?.cells, [{ row: 0, col: 0, value: null }]);
});

test("undo and redo step through whole edits, and are saved like edits", () => {
  const s = session();
  s.edit([{ index: 0, value: 1 }, { index: 1, value: 2 }]);
  s.edit([{ index: 2, value: 3 }]);
  assert.deepEqual(s.undo(), [2]);
  assert.deepEqual([...s.values.slice(0, 3)], [1, 2, 26]);
  assert.deepEqual(s.undo(), [0, 1]);
  assert.deepEqual([...s.values.slice(0, 3)], [24, 25, 26]);
  assert.equal(s.canUndo, false);
  assert.deepEqual(s.redo(), [0, 1]);
  assert.deepEqual([...s.values.slice(0, 3)], [1, 2, 26]);

  // What's sent is the readings as they now stand, once each
  const cells = s.takeBatch()?.cells ?? [];
  assert.deepEqual(cells.sort((a, b) => a.col - b.col), [
    { row: 0, col: 0, value: 1 },
    { row: 0, col: 1, value: 2 },
    { row: 0, col: 2, value: 26 },
  ]);
  s.edit([{ index: 5, value: 9 }]);
  assert.equal(s.canRedo, false, "a new edit ends the redo trail");
});

test("edits made while a save is on its way go in the next one, newest value winning", () => {
  const s = session();
  s.edit([{ index: 0, value: 1 }]);
  s.takeBatch();
  s.edit([{ index: 0, value: 2 }]);
  s.settle(saved("v2", 2));
  assert.equal(s.stateOf(0), "unsaved");
  assert.deepEqual(s.takeBatch(), { base: "v2", cells: [{ row: 0, col: 0, value: 2 }] });
});

test("readings saved elsewhere are shown, unless the engineer has their own value there", () => {
  const s = session();
  s.edit([{ index: 0, value: 1 }]);
  s.takeBatch();
  s.edit([{ index: 1, value: 5 }]);   // typed while the save was on its way
  const settled = s.settle(saved("v3", 3, [
    { row: 1, col: 2, value: 30 },
    { row: 0, col: 1, value: 99 },
    { row: 1, col: 1, value: null },
  ]));
  assert.deepEqual(settled, { changed: [5, 4], reload: false });
  assert.equal(s.values[5], 30);
  assert.equal(s.values[1], 5, "the engineer's own value stays");
});

test("a conflict keeps the engineer's value and holds it back; the rest saves", () => {
  const s = session();
  s.edit([{ index: 0, value: 1 }, { index: 2, value: 3 }]);
  s.takeBatch();
  s.settle({
    outcome: "conflict",
    scan: scan("v2", 2),
    others: [{ row: 1, col: 0, value: 20 }],
    conflicts: [{ row: 0, col: 0, base: 24, theirs: 50, yours: 1 }],
    reload: false,
  });
  assert.equal(s.values[0], 1, "still the engineer's value");
  assert.equal(s.stateOf(0), "conflict");
  assert.equal(s.conflictCount, 1);
  assert.equal(s.values[3], 20);
  assert.deepEqual(s.takeBatch(), { base: "v2", cells: [{ row: 0, col: 2, value: 3 }] }, "the rest goes again");
  s.settle(saved("v3", 3));

  // Editing the conflicting reading again changes what would be kept, still held back
  s.edit([{ index: 0, value: 2 }]);
  assert.equal(s.takeBatch(), null);
  assert.deepEqual(s.conflictList, [{ index: 0, base: 24, theirs: 50, yours: 2 }]);

  assert.deepEqual(s.resolve([0], "mine"), [0]);
  assert.deepEqual(s.takeBatch(), { base: "v3", cells: [{ row: 0, col: 0, value: 2 }] });
});

test("taking theirs shows the saved value and sends nothing", () => {
  const s = session();
  s.edit([{ index: 4, value: 1 }]);
  s.takeBatch();
  s.settle({
    outcome: "conflict",
    scan: scan("v2", 2),
    others: [],
    conflicts: [{ row: 1, col: 1, base: null, theirs: 30, yours: 1 }],
    reload: false,
  });
  assert.deepEqual(s.resolve([4], "theirs"), [4]);
  assert.equal(s.values[4], 30);
  assert.equal(s.stateOf(4), null);
  assert.equal(s.takeBatch(), null);
});

test("a failed save loses nothing", () => {
  const s = session();
  s.edit([{ index: 0, value: 1 }, { index: 1, value: 2 }]);
  s.takeBatch();
  s.edit([{ index: 1, value: 3 }]);
  s.failed();
  assert.equal(s.unsavedCount, 2);
  const cells = s.takeBatch()?.cells ?? [];
  assert.deepEqual(cells.sort((a, b) => a.col - b.col), [
    { row: 0, col: 0, value: 1 },
    { row: 0, col: 1, value: 3 },
  ]);
});

test("rebase takes the saved readings and keeps the engineer's own on top", () => {
  const s = session();
  s.edit([{ index: 2, value: 7 }]);
  s.rebase(new Float64Array([1, 1, 1, 1, 1, 1]), "v9", 9);
  assert.deepEqual([...s.values], [1, 1, 7, 1, 1, 1]);
  assert.equal(s.base, "v9");
  assert.deepEqual(s.takeBatch(), { base: "v9", cells: [{ row: 0, col: 2, value: 7 }] });
});

test("typed and pasted values", () => {
  assert.equal(parseReading("24.5"), 24.5);
  assert.equal(parseReading(" 24,5 "), 24.5);
  assert.ok(Number.isNaN(parseReading("")));
  assert.ok(Number.isNaN(parseReading(null)));
  assert.equal(parseReading("abc"), "invalid");
  assert.equal(parseReading("1e999"), "invalid");

  // A 2 x 3 block from Excel at row 1, column 1 of a 2 x 3 scan: only what fits, text skipped
  assert.deepEqual(pasteChanges("1\t2\t3\r\n4\tx\t6\r\n", 1, 1, 2, 3), [
    { index: 4, value: 1 },
    { index: 5, value: 2 },
  ]);
  assert.deepEqual(pasteChanges("8\t\n", 0, 0, 2, 3).map((c) => [c.index, c.value]), [[0, 8], [1, NaN]]);
});
