// What bringing in v1's work says (M11 slice 2). The backend works out what a v1 folder holds and
// what of it is here already (backend/services/v1_import.py::offer); this only words it.
import type { V1ImportOffer, V1ImportRun } from "../../api/client.ts";

type Part = V1ImportOffer["parts"][number];

const count = new Intl.NumberFormat("en-GB");
const plural = (n: number, one: string, many = `${one}s`) => `${count.format(n)} ${n === 1 ? one : many}`;

const NAMES: Record<Part["what"], [string, string]> = {
  scans: ["scan", "scans"],
  batches: ["batch", "batches"],
  presets: ["preset", "presets"],
  flaws: ["flaw", "flaws"],
  flaw_batches: ["flaw batch", "flaw batches"],
  fatigue_presets: ["fatigue preset", "fatigue presets"],
};

/** The text with its first letter a capital. */
export const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** "Flaw batches": a part's name as a column label. */
export function partLabel(what: Part["what"]): string {
  return capital(NAMES[what][1]);
}

/** "3 scans, 1 batch and 2 flaws": the parts with anything new, or "nothing new" when there is none. */
export function newText(offer: V1ImportOffer): string {
  const bits = offer.parts.filter((p) => p.count > p.here).map((p) => plural(p.count - p.here, ...NAMES[p.what]));
  if (!bits.length) return "nothing new";
  return bits.length === 1 ? bits[0]! : `${bits.slice(0, -1).join(", ")} and ${bits[bits.length - 1]}`;
}

/** Under a part's count: how much of it is here already. */
export function hereText(part: Part): string {
  if (part.count === 0) return "none in v1";
  if (part.here === 0) return "all new";
  return part.here === part.count ? "all here already" : `${count.format(part.here)} here already`;
}

/** The headline once an import has run: what came across, what was here already, what failed. */
export function runText(run: V1ImportRun): string {
  const scans = run.came_across.filter((i) => i.kind === "scan").length;
  const flaws = run.came_across.length - scans;
  const across = [scans && plural(scans, "scan"), flaws && plural(flaws, "flaw")].filter(Boolean).join(" and ");
  const parts = [across ? `${across} came across` : "Nothing new came across"];
  if (run.already_here) parts.push(`${count.format(run.already_here)} ${run.already_here === 1 ? "was" : "were"} here already`);
  if (run.failures.length) parts.push(`${count.format(run.failures.length)} couldn't come across`);
  return `${parts.join("; ")}.`;
}
