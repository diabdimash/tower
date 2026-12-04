// npm test: the flaw list grouped by flaw batch.
import assert from "node:assert/strict";
import { test } from "node:test";

import type { FlawRow } from "../../api/client.ts";
import { crackText, groupText, shownGroups, type FlawsOverview, type FlawSummary } from "./flawGroups.ts";
import { parseList } from "./listState.ts";

function row(id: string, life: number | null, batch: string | null, state: FlawRow["state"] = "up_to_date"): FlawRow {
  return {
    id,
    name: id,
    created_at: "2026-01-01T00:00:00Z",
    batch: batch ? { id: batch, name: batch.toUpperCase() } : null,
    preset: null,
    weld_type: "B",
    crack_location: "EXT",
    histogram: null,
    state,
    why: [],
    answer: life == null ? null : ({ remaining_life_years: life } as FlawRow["answer"]),
    v1: null,
  } as FlawRow;
}

const summary = (over: Partial<FlawSummary>): FlawSummary =>
  ({ flaws: 3, red: 0, amber: 0, ok: 0, stale: 0, older_engine: 0, never: 0, not_ready: 0, needs_assessing: 0, lowest: null, ...over }) as FlawSummary;

const overview = {
  groups: [
    { batch: { id: "ra", name: "RA" }, summary: summary({}), rows: [row("RA-01", 30, "ra"), row("RA-02", 7, "ra"), row("RA-03", null, "ra", "never")] },
    { batch: null, summary: summary({ flaws: 1 }), rows: [row("J-1", 60, null, "stale")] },
  ],
} as unknown as FlawsOverview;

test("groups keep the batch's order, or put the lowest first with no answer last", () => {
  assert.deepEqual(shownGroups(overview, parseList(""))[0]!.rows.map((r) => r.id), ["RA-01", "RA-02", "RA-03"]);
  assert.deepEqual(shownGroups(overview, parseList("?sort=life"))[0]!.rows.map((r) => r.id), ["RA-02", "RA-01", "RA-03"]);
});

test("filters keep whole groups out when none of their flaws match", () => {
  assert.deepEqual(shownGroups(overview, parseList("?show=stale")).map((g) => g.batch?.id ?? null), [null]);
  assert.deepEqual(shownGroups(overview, parseList("?batch=none")).map((g) => g.rows.length), [1]);
  assert.deepEqual(shownGroups(overview, parseList("?q=ra-02")).map((g) => g.rows.map((r) => r.id)), [["RA-02"]]);
});

test("a crack and a group are said in a few words", () => {
  assert.equal(crackText({ initial_a_mm: 1.6, initial_2c_mm: 4, embedment_p_mm: null }), "1.6 · 4.0 · –");
  assert.equal(crackText({ initial_a_mm: null, initial_2c_mm: null, embedment_p_mm: null }), "–");
  const lowest = { remaining_life_years: 7, flaw_id: "x", name: "x", level: "red", failure_mode: null, state: "up_to_date" } as FlawSummary["lowest"];
  assert.equal(groupText(summary({ lowest })), "lowest 7.0 y · up to date");
  assert.equal(groupText(summary({ lowest, stale: 1, not_ready: 2 })), "lowest 7.0 y · 1 stale, 2 not ready");
  assert.equal(groupText(summary({ flaws: 1, lowest })), "7.0 y · up to date");
  assert.equal(groupText(summary({ never: 3 })), "no answers · 3 not assessed");
});
