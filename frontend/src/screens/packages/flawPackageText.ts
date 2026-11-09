// What the package dialog says for a .flaw (M8 slice 10): the same as for a
// .corr (packageText.ts), with a flaw's stress histogram where a scan has
// readings. The backend works it all out (backend/services/flaw_package_import.py);
// this only words it.
import type { FlawImportOrder, FlawImportRun, FlawPackagePreview, FlawPreview } from "../../api/client.ts";
import { FIELDS, LABELS, type FlawKey } from "../flaws/flawFields.ts";
import { histogramText } from "../flaws/listState.ts";
import { onlyHere } from "./packageText.ts";

const count = new Intl.NumberFormat("en-GB");
const plural = (n: number, one: string, many = `${one}s`) => `${count.format(n)} ${n === 1 ? one : many}`;
export const flaws = (n: number) => plural(n, "flaw");

const FIELD = Object.fromEntries(FIELDS.map((f) => [f.key, f])) as Record<FlawKey, (typeof FIELDS)[number]>;
const value = (v: unknown, unit?: string) => {
  if (v === null || v === undefined) return "none";
  if (typeof v === "boolean") return v ? "on" : "off";
  return `${String(v)}${unit ? ` ${unit}` : ""}`;
};

/** "Depth (a): 1.8 mm here, 2 mm in the package"; a weld side's input says which side. */
export function flawDifferenceText(d: { name: string; here: unknown; package: unknown }): string {
  const field = FIELD[d.name as FlawKey];
  const label = Object.hasOwn(LABELS, d.name) ? LABELS[d.name as FlawKey] : d.name;
  return `${label}: ${value(d.here, field?.unit)} here, ${value(d.package, field?.unit)} in the package`;
}

/** "5,000 ft · zone A · Brava here, 5,000 ft · zone C · Brava in the package" */
export function histogramDifferenceText(f: Pick<FlawPreview, "histogram_here" | "histogram_package">): string {
  return `${histogramText(f.histogram_here)} here, ${histogramText(f.histogram_package)} in the package`;
}

/** "Adds 2 answers and 1 v1 result" over the flaws here, or null when there is nothing to add. */
export function flawAddsText(list: FlawPreview[]): string | null {
  const here = list.filter((f) => f.here);
  const parts = [
    [here.reduce((n, f) => n + f.assessments_to_add, 0), "answer"],
    [here.reduce((n, f) => n + f.v1_results_to_add, 0), "v1 result"],
  ]
    .filter(([n]) => (n as number) > 0)
    .map(([n, what]) => plural(n as number, what as string));
  if (parts.length === 0) return null;
  return `Adds ${parts.join(" and ")}`;
}

/** Flaws here that have no histogram, which take the package's whatever is chosen. */
export function histogramsTaken(list: FlawPreview[]): FlawPreview[] {
  return list.filter((f) => f.here && !f.histogram_here && f.histogram_package);
}

/** The three ways a flaw batch here can take the package's, each with what it would do here. */
export function flawBatchChoices(p: FlawPackagePreview): { value: NonNullable<FlawImportOrder["batch"]>; label: string; detail: string }[] {
  const b = p.batch!;
  const missing = b.missing_here ? `Adds ${flaws(b.missing_here)} at the end` : "Adds no flaws";
  return [
    { value: "keep_order", label: "Keep this order", detail: `${missing}; the flaw batch's order here stays.` },
    {
      value: "package_order",
      label: "Take the package's order",
      detail: `${missing}, and orders the flaw batch as the package does${b.only_here ? `; ${onlyHere(b.only_here, "flaw")} ${b.only_here === 1 ? "goes" : "go"} last` : ""}.`,
    },
    {
      value: "as_package",
      label: "Make it the package's flaw batch",
      detail: `Its flaws and order become the package's${b.only_here ? `; ${onlyHere(b.only_here, "flaw")} ${b.only_here === 1 ? "is" : "are"} taken out (kept, in no flaw batch)` : ""}.`,
    },
  ];
}

/** What the import did, said once it has finished. */
export function flawImportedText(run: FlawImportRun, p: FlawPackagePreview, order: FlawImportOrder): string {
  const failed = run.failures.length ? `; ${plural(run.failures.length, "flaw")} couldn't be imported` : "";
  if (order.mode === "copy") return `Imported ${flaws(run.done)} as copies${p.batch ? ", in a new flaw batch" : ""}${failed}.`;
  const here = p.flaws.filter((f) => f.here);
  if (here.length === 0) return `Imported ${flaws(run.done)}${p.batch ? `, as ${p.batch.name}` : ""}${failed}.`;
  const chosen = (ids: string[] | null | undefined, id: string) => !ids || ids.includes(id);
  const histograms = here.filter((f) => f.histogram_differs && chosen(order.histograms_from_package, f.flaw_id)).length + histogramsTaken(p.flaws).length;
  const inputs = here.filter((f) => f.inputs.length && chosen(order.inputs_from_package, f.flaw_id)).length;
  const added = p.new_flaws ? `${flaws(p.new_flaws)} added, ` : "";
  const parts = [
    histograms ? `the package's stress histogram taken on ${flaws(histograms)}` : null,
    inputs ? `its inputs taken on ${flaws(inputs)}` : null,
    flawAddsText(p.flaws)?.replace(/^Adds/, "added") ?? null,
  ].filter(Boolean);
  return `Merged ${flaws(run.done)}: ${added}${parts.length ? parts.join("; ") : "nothing new for the flaws here"}${failed}.`;
}
