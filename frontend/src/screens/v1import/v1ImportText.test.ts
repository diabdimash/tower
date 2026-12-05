// npm test: bringing in v1's work words what the backend worked out.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { V1ImportOffer, V1ImportRun } from "../../api/client.ts";
import { hereText, newText, partLabel, runText } from "./v1ImportText.ts";

type Part = V1ImportOffer["parts"][number];

const offer = (parts: [Part["what"], number, number][]): V1ImportOffer => ({
  folder: "C:\\Users\\x\\AppData\\Local\\Tower", usual: true, found: true, why_not: null,
  parts: parts.map(([what, count, here]) => ({ what, count, here })),
  new: parts.reduce((n, [, c, h]) => n + c - h, 0), left_out: [], notes: [],
});

const run = (over: Partial<V1ImportRun>): V1ImportRun => ({
  job_id: "j", folder: "v1", state: "finished", total: 0, done: 0, came_across: [], already_here: 0, failures: [], ...over,
});

test("what is new, by part, in plain words", () => {
  assert.equal(newText(offer([["scans", 4, 1], ["batches", 1, 0], ["presets", 2, 2], ["flaws", 2, 0]])), "3 scans, 1 batch and 2 flaws");
  assert.equal(newText(offer([["flaw_batches", 1, 0]])), "1 flaw batch");
  assert.equal(newText(offer([["scans", 4, 4], ["fatigue_presets", 0, 0]])), "nothing new");
  assert.equal(newText(offer([["scans", 1200, 0]])), "1,200 scans");
});

test("each part's label and how much of it is here", () => {
  assert.equal(partLabel("fatigue_presets"), "Fatigue presets");
  assert.equal(hereText({ what: "scans", count: 0, here: 0 }), "none in v1");
  assert.equal(hereText({ what: "scans", count: 4, here: 0 }), "all new");
  assert.equal(hereText({ what: "scans", count: 4, here: 4 }), "all here already");
  assert.equal(hereText({ what: "scans", count: 4, here: 1 }), "1 here already");
});

test("what a run did", () => {
  const scan = (name: string) => ({ kind: "scan" as const, id: name, name });
  assert.equal(runText(run({ came_across: [scan("a"), scan("b"), { kind: "flaw", id: "f", name: "f" }] })), "2 scans and 1 flaw came across.");
  assert.equal(runText(run({ already_here: 4 })), "Nothing new came across; 4 were here already.");
  assert.equal(
    runText(run({ came_across: [scan("a")], already_here: 1, failures: [{ kind: "scan", name: "b", error: "gone" }] })),
    "1 scan came across; 1 was here already; 1 couldn't come across.",
  );
});
