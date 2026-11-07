// npm test. readings.fixture.bin is written by api/readings.py
// (tests/test_api.py keeps it current), so this checks the two ends agree.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import { decodeReadings } from "./readings.ts";

function fixture(): ArrayBuffer {
  const file = readFileSync(new URL("./readings.fixture.bin", import.meta.url));
  return file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer;
}

test("decodes what the backend encodes", () => {
  const r = decodeReadings(fixture());
  assert.equal(r.nRows, 3);
  assert.equal(r.nCols, 2);
  assert.deepEqual(r.rowLabels, ["0 mm", "6 mm", "12 mm"]);
  assert.deepEqual(r.columnLabels, ["0°", "120°"]);
  assert.equal(r.fingerprint.length, 64);
  assert.deepEqual(Array.from(r.values.subarray(2, 6)), [-0, 25.5, 23.0, 0.001]);
  assert.equal(r.values[0], 24.1);
  assert.ok(Number.isNaN(r.values[1]));
});

test("refuses anything else", () => {
  assert.throws(() => decodeReadings(new TextEncoder().encode("{}").buffer as ArrayBuffer), /not a Tower/);
  const short = fixture().slice(0, fixture().byteLength - 8);
  assert.throws(() => decodeReadings(short), /expected 6 readings/);
});
