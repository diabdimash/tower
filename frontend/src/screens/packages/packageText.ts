// What the package dialog says (M7 slice 6): where a package came from, what
// importing it would do here, and what an import did. The backend works all of
// it out (backend/services/package_import.py); this only words it.
import type { ImportOrder, ImportRun, PackagePreview, ScanPreview } from "../../api/client.ts";
import { FIELDS } from "../assessment/inputFields.ts";

const count = new Intl.NumberFormat("en-GB");
const plural = (n: number, one: string, many = `${one}s`) => `${count.format(n)} ${n === 1 ? one : many}`;
export const scans = (n: number) => plural(n, "scan");

/** "8 Nov 2026, 14:05" in this machine's time. */
export function when(iso: string): string {
  const d = new Date(iso);
  const month = d.toLocaleString("en-GB", { month: "short" });
  return `${d.getDate()} ${month} ${d.getFullYear()}, ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
}

export function sizeText(bytes: number): string {
  if (bytes >= 1e9) return `${(bytes / 1e9).toFixed(1)} GB`;
  if (bytes >= 1e6) return `${Math.round(bytes / 1e6)} MB`;
  return `${Math.max(1, Math.round(bytes / 1e3))} KB`;
}

/** "Shared 8 Nov 2026, 14:05 from LAB-PC-2 by jsmith · 224 MB · current state"; a v1 package says it is one. A .flaw's too. */
export function originText(p: Pick<PackagePreview, "origin" | "size_bytes" | "history"> & { v1_format?: number | null }): string {
  const o = p.origin;
  if (p.v1_format != null) return `Exported by Tower v1 on ${when(o.shared_at)} · ${sizeText(p.size_bytes)} · a v1 package, read as the v1 import reads v1's data`;
  return `Shared ${when(o.shared_at)} from ${o.machine ?? "an unknown machine"} by ${o.user ?? "an unknown user"} · ${sizeText(p.size_bytes)} · ${p.history === "full" ? "full history" : "current state"}`;
}

const LABELS = Object.fromEntries(FIELDS.map((f) => [f.key, f])) as Record<string, (typeof FIELDS)[number]>;
const value = (v: unknown, unit?: string) =>
  v === null || v === undefined ? "none" : typeof v === "boolean" ? (v ? "on" : "off") : `${String(v)}${unit ? ` ${unit}` : ""}`;

/** "Corrosion rate: 0.285 mm/yr here, 0.315 mm/yr in the package" */
export function differenceText(d: { name: string; here: unknown; package: unknown }): string {
  const field = LABELS[d.name];
  return `${field?.label ?? d.name}: ${value(d.here, field?.unit)} here, ${value(d.package, field?.unit)} in the package`;
}

/** How the readings of the scans here stand, as counts; changed on both sides listed apart. */
export function readingsCounts(list: ScanPreview[]) {
  const here = list.filter((s) => s.here);
  return {
    theirs: here.filter((s) => s.readings === "theirs_newer").length,
    ours: here.filter((s) => s.readings === "ours_newer").length,
    same: here.filter((s) => s.readings === "same").length,
    both: here.filter((s) => s.readings === "both_changed"),
  };
}

/** "Adds 2 readings versions, 1 answer and 3 v1 results" over the scans here, or null when there is nothing to add. */
export function addsText(list: ScanPreview[]): string | null {
  const here = list.filter((s) => s.here);
  const parts = [
    [here.reduce((n, s) => n + s.versions_to_add, 0), "readings version"],
    [here.reduce((n, s) => n + s.assessments_to_add, 0), "answer"],
    [here.reduce((n, s) => n + s.v1_results_to_add, 0), "v1 result"],
  ]
    .filter(([n]) => (n as number) > 0)
    .map(([n, what]) => plural(n as number, what as string));
  if (parts.length === 0) return null;
  return `Adds ${parts.length > 1 ? `${parts.slice(0, -1).join(", ")} and ${parts.at(-1)}` : parts[0]}`;
}

/** The three ways a batch here can take the package's, each with what it would do here. */
export function batchChoices(p: PackagePreview): { value: ImportOrder["batch"] & string; label: string; detail: string }[] {
  const b = p.batch!;
  const missing = b.missing_here ? `adds ${scans(b.missing_here)} at the end` : "adds no scans";
  return [
    { value: "keep_order", label: "Keep this order", detail: `${missing[0]!.toUpperCase()}${missing.slice(1)}; the batch's order here stays.` },
    {
      value: "package_order",
      label: "Take the package's order",
      detail: `${missing[0]!.toUpperCase()}${missing.slice(1)}, and orders the batch as the package does${b.only_here ? `; ${onlyHere(b.only_here, "scan")} ${b.only_here === 1 ? "goes" : "go"} last` : ""}.`,
    },
    {
      value: "as_package",
      label: "Make it the package's batch",
      detail: `Its scans and order become the package's${b.only_here ? `; ${onlyHere(b.only_here, "scan")} ${b.only_here === 1 ? "is" : "are"} taken out (kept, in no batch)` : ""}.`,
    },
  ];
}

/** "the scan only here", "the 2 scans only here" */
export function onlyHere(n: number, item: string): string {
  return n === 1 ? `the ${item} only here` : `the ${plural(n, item)} only here`;
}

/** What happens to each preset the package brings (a fatigue preset, for a .flaw). */
export function presetText(status: string, name: string, filename: string): string {
  if (status === "here") return `${name}: this machine's is kept`;
  if (status === "name_taken") return `${name}: added as "${name} (from ${filename.replace(/\.(corr|flaw)$/i, "")})", as another preset here has the name`;
  return `${name}: added`;
}

/** What the import did, said once it has finished. */
export function importedText(run: ImportRun, p: PackagePreview, order: ImportOrder): string {
  const failed = run.failures.length ? `; ${plural(run.failures.length, "scan")} couldn't be imported` : "";
  if (order.mode === "copy") return `Imported ${scans(run.done)} as copies${p.batch ? ", in a new batch" : ""}${failed}.`;
  const here = p.scans.filter((s) => s.here);
  if (here.length === 0) return `Imported ${scans(run.done)}${p.batch ? `, as ${p.batch.name}` : ""}${failed}.`;
  const counts = readingsCounts(p.scans);
  const current = counts.theirs + counts.both.filter((s) => order.current_from_package?.includes(s.scan_id)).length;
  const inputs = here.filter((s) => s.inputs.length && (!order.inputs_from_package || order.inputs_from_package.includes(s.scan_id))).length;
  const added = p.new_scans ? `${scans(p.new_scans)} added, ` : "";
  const parts = [
    current ? `the package's readings made current on ${scans(current)}` : null,
    inputs ? `its inputs taken on ${scans(inputs)}` : null,
    addsText(p.scans)?.replace(/^Adds/, "added") ?? null,
  ].filter(Boolean);
  return `Merged ${scans(run.done)}: ${added}${parts.length ? parts.join("; ") : "nothing new for the scans here"}${failed}.`;
}

/** An input that differs, for the table: its label, and its value here and in the package with the unit. */
export function inputCells(d: { name: string; here: unknown; package: unknown }): { label: string; here: string; package: string } {
  const field = LABELS[d.name];
  return { label: field?.label ?? d.name, here: value(d.here, field?.unit), package: value(d.package, field?.unit) };
}

/** What a merge of a .corr settles without asking: said so the dialog can show there is nothing to decide about it. */
export function settledScans(p: PackagePreview): string[] {
  const here = p.scans.filter((s) => s.here);
  if (!here.length) return [];
  const out: string[] = [];
  const b = p.batch;
  if (b?.here && !b.missing_here && !b.only_here && !b.order_differs) out.push(`Batch "${b.here_name ?? b.name}" is here with the same ${scans(b.scans)} in the same order.`);
  const counts = readingsCounts(p.scans);
  if (counts.same === here.length) out.push(`The readings are the same on both sides for all ${scans(here.length)}.`);
  if (!here.some((s) => s.inputs.length)) out.push("No input differs.");
  if (!addsText(p.scans)) out.push("No readings versions, answers or v1 results that aren't here already.");
  for (const q of p.presets.filter((q) => q.status === "here")) out.push(`Preset ${q.name} is here already.`);
  return out;
}
