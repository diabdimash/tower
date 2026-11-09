// npm test: .corr and .flaw files go to the package dialog, the rest are imported as measurement files.
import assert from "node:assert/strict";
import { test } from "node:test";

import { isPackage, splitPackages } from "./openPackage.ts";

test("packages are told apart by their extension", () => {
  const files = [{ name: "a.CSV" }, { name: "Riser A 2026-11-08.corr" }, { name: "b.xlsx" }, { name: "OLD.CORR" }, { name: "J-2.flaw" }] as File[];
  const { packages, others } = splitPackages(files);
  assert.deepEqual(packages.map((f) => f.name), ["Riser A 2026-11-08.corr", "OLD.CORR", "J-2.flaw"]);
  assert.deepEqual(others.map((f) => f.name), ["a.CSV", "b.xlsx"]);
  assert.equal(isPackage({ name: "corr.csv" }), false);
  assert.equal(isPackage({ name: "flaw.xlsx" }), false);
});
