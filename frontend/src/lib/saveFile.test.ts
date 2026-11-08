// npm test: Save As first, then the file written where it was asked; a download where there is no Save As.
import assert from "node:assert/strict";
import { test } from "node:test";

import { chooseSaveTarget, saveTo, XLSX, type FileHandle, type Picker } from "./saveFile.ts";

const failing = (name: string): Picker => async () => {
  throw Object.assign(new Error(name), { name });
};

test("Save As is asked with the name and the workbook's kind; cancelling it does nothing", async () => {
  const handle: FileHandle = { name: "Brava.xlsx", createWritable: async () => ({ write: async () => {}, close: async () => {} }) };
  let asked: unknown;
  const target = await chooseSaveTarget("Brava export.xlsx", XLSX, async (options) => {
    asked = options;
    return handle;
  });
  assert.deepEqual(target, { kind: "file", handle });
  assert.deepEqual(asked, { suggestedName: "Brava export.xlsx", types: [{ description: "Excel workbook", accept: { [XLSX.mime]: [".xlsx"] } }] });
  assert.equal(await chooseSaveTarget("x.xlsx", XLSX, failing("AbortError")), null);
});

test("without Save As, or when it is refused, the file is downloaded", async () => {
  assert.deepEqual(await chooseSaveTarget("x.xlsx", XLSX, undefined), { kind: "download" });
  assert.deepEqual(await chooseSaveTarget("x.xlsx", XLSX, failing("SecurityError")), { kind: "download" });
});

test("the file is written where Save As said, under the name chosen there", async () => {
  const written: Blob[] = [];
  let closed = false;
  const handle: FileHandle = {
    name: "my name.xlsx",
    createWritable: async () => ({ write: async (b) => void written.push(b), close: async () => void (closed = true) }),
  };
  const fetcher = (async (url: string) => {
    assert.equal(url, "/api/exports/j1/file");
    return new Response("workbook bytes");
  }) as typeof fetch;
  assert.equal(await saveTo({ kind: "file", handle }, "/api/exports/j1/file", "server name.xlsx", fetcher), "my name.xlsx");
  assert.equal(await written[0]!.text(), "workbook bytes");
  assert.ok(closed);

  const missing = (async () => new Response("", { status: 409 })) as typeof fetch;
  await assert.rejects(saveTo({ kind: "file", handle }, "/x", "x.xlsx", missing), /couldn't be read \(409\)/);
});
