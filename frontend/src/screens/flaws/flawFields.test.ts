// npm test: the flaw screen's inputs: every one shown once, their choices, and which apply.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import { choiceValue, FIELDS, GROUPS, groupNotUsed, LABELS, notUsed, withLabels } from "./flawFields.ts";

const schema = JSON.parse(readFileSync(new URL("../../api/openapi.json", import.meta.url), "utf8"));
const inputs = schema.components.schemas.FlawInputs.properties as Record<string, { enum?: unknown[]; anyOf?: { enum?: unknown[] }[] }>;

test("every fatigue input is on the screen exactly once", () => {
  const shown = FIELDS.map((f) => f.key);
  assert.equal(new Set(shown).size, shown.length);
  assert.deepEqual([...shown].sort(), Object.keys(inputs).sort());
});

test("each choice offers exactly the values the backend takes, as their own type", () => {
  for (const field of FIELDS.filter((f) => f.kind === "choice")) {
    const allowed = inputs[field.key]!.enum ?? [];
    assert.deepEqual([...field.choices!.map((c) => c.value)].sort(), [...allowed].sort(), field.key);
  }
  const edition = FIELDS.find((f) => f.key === "bs7910_version")!;
  assert.equal(choiceValue(edition, "2005"), 2005);
  assert.equal(choiceValue(FIELDS.find((f) => f.key === "crack_location")!, "EMB"), "EMB");
});

test("an input that doesn't apply says why; a weld side's group says it once", () => {
  const rules = {
    embedment_p_mm: { applies: false, required: false, why: "Only an embedded crack has an embedment depth" },
    cathodic_protection: { applies: true, required: true, why: null },
    ...Object.fromEntries(GROUPS.find((g) => g.id === "pf")!.fields.map((f) => [f.key, { applies: false, required: false, why: "pipe to pipe" }])),
  };
  assert.equal(notUsed(rules, "embedment_p_mm"), "Only an embedded crack has an embedment depth");
  assert.equal(notUsed(rules, "cathodic_protection"), null);
  assert.equal(notUsed(rules, "outer_diameter_mm"), null);   // no rule: always applies
  assert.equal(groupNotUsed(rules, GROUPS.find((g) => g.id === "pf")!), "pipe to pipe");
  assert.equal(groupNotUsed(rules, GROUPS.find((g) => g.id === "crack")!), null);   // only one of its inputs
});

test("input names in the backend's words become their labels, a weld side's saying which", () => {
  assert.equal(withLabels("inputs changed: initial_a_mm, pf_yield_mpa, paris_delta_K_th"), "inputs changed: Depth (a), Pipe-flange yield strength (σy), ΔK threshold");
  assert.equal(withLabels("the stress histogram changed"), "the stress histogram changed");
  assert.equal(LABELS.scf_pp_ktm, "Pipe-pipe ktm (membrane SCF)");
});
