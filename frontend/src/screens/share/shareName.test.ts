// npm test: a package's suggested name is the backend's (tests/test_backend_share.py test_package_names).
import assert from "node:assert/strict";
import { test } from "node:test";

import { packageName, shareTitle, sharingText } from "./shareName.ts";

const when = new Date(2026, 10, 8, 14, 5);
const of = (batchName: string | null, scanName: string | null, count: number, selection = false) => ({ batchName, scanName, count, selection });

test("the name is the backend's", () => {
  assert.equal(packageName(of("Brava: main tubes", null, 340), when), "Brava_ main tubes 2026-11-08.corr");
  assert.equal(packageName(of("Riser A", null, 1), when), "Riser A 2026-11-08.corr");
  assert.equal(packageName(of("Riser A", "joint.xlsx", 1), when), "joint 2026-11-08.corr");
  assert.equal(packageName(of("Riser A", null, 3, true), when), "Riser A (3 scans) 2026-11-08.corr");
  assert.equal(packageName(of(null, null, 3), when), "3 scans 2026-11-08.corr");
  assert.equal(packageName(of(null, "BVS-001--MW.CSV", 1), when), "BVS-001--MW 2026-11-08.corr");
  assert.equal(packageName(of(null, "///", 1), when), "___ 2026-11-08.corr");
});

test("a .flaw is named the same way by its flaws (tests/test_api_flaw_packages.py)", () => {
  const flaws = (batchName: string | null, flawName: string | null, count: number, selection = false) => ({ ...of(batchName, flawName, count, selection), kind: "flaw" as const });
  assert.equal(packageName(flaws("Riser A", null, 3), when), "Riser A 2026-11-08.flaw");
  assert.equal(packageName(flaws("Riser A", null, 2, true), when), "Riser A (2 flaws) 2026-11-08.flaw");
  assert.equal(packageName(flaws(null, null, 2), when), "2 flaws 2026-11-08.flaw");
  assert.equal(packageName(flaws("Riser A", "J-2.csv", 1, true), when), "J-2.csv 2026-11-08.flaw");   // a flaw's name is not a file's
  assert.equal(shareTitle(flaws("Riser A", null, 2, true)), "Export 2 flaws");
});

test("what the dialog and button say", () => {
  assert.equal(shareTitle(of("Riser A", null, 340)), "Export Riser A");
  assert.equal(shareTitle(of("Riser A", null, 3, true)), "Export 3 scans");
  assert.equal(shareTitle(of("Riser A", "BVS-001--MW.CSV", 1, true)), "Export BVS-001--MW.CSV");
  assert.equal(sharingText(null), "Packing…");
  assert.equal(sharingText(0.416), "Packing 41%");
});
