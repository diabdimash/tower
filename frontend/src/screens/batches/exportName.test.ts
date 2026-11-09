// npm test: the workbook's suggested name is the backend's, and the button says how far it has got.
import assert from "node:assert/strict";
import { test } from "node:test";

import { batchExportName, flawExportName, exportingText } from "./exportName.ts";

test("the name is the backend's (tests/test_backend_batch_export.py test_the_offered_name)", () => {
  const when = new Date(2026, 10, 8, 14, 5);
  assert.equal(batchExportName("Brava: main tubes", when), "Brava_ main tubes export 2026-11-08.xlsx");
  assert.equal(batchExportName("///", when), "___ export 2026-11-08.xlsx");
  assert.equal(batchExportName("   ", when), "batch export 2026-11-08.xlsx");
  assert.equal(batchExportName("Jöint (2)", when), "Jöint (2) export 2026-11-08.xlsx");   // letters of any language, as Python's isalnum
});

test("a flaw batch's name is the backend's too (tests/test_backend_flaw_export.py)", () => {
  const when = new Date(2026, 10, 9, 9, 0);
  assert.equal(flawExportName("Riser A", when), "Riser A fatigue export 2026-11-09.xlsx");
  assert.equal(flawExportName("  ", when), "flaw batch fatigue export 2026-11-09.xlsx");
});

test("how far the export has got", () => {
  assert.equal(exportingText(undefined), "Exporting…");
  assert.equal(exportingText(0.416), "Exporting 41%");
});
