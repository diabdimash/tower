// What the compress dialog says: what compress would do, grouped the way it
// is done (by pipe type and readings round the pipe), and how a run went.
import type { CompressPlan, CompressRun, Compression } from "../../api/client.ts";

const count = new Intl.NumberFormat("en-GB");
export const scans = (n: number) => `${count.format(n)} scan${n === 1 ? "" : "s"}`;

/** "164 → 64", as the batch table marks a compressed scan. */
export function compressedText(c: Compression): string {
  return `${c.from_cols} → ${c.to_cols}`;
}

export type Group = { key: string; title: string; scans: CompressPlan[] };

/** The scans compress takes, one group per pipe type and width, in the order first met. */
export function groups(plans: CompressPlan[]): Group[] {
  const found = new Map<string, Group>();
  for (const plan of plans) {
    const c = plan.compression;
    if (!c) continue;
    const key = `${c.pipe_type}:${c.from_cols}`;
    if (!found.has(key)) found.set(key, { key, title: `${c.pipe_type}: ${compressedText(c)} round the pipe`, scans: [] });
    found.get(key)!.scans.push(plan);
  }
  return [...found.values()];
}

/** The refusals, one group per reason, so 40 scans already compressed read as one line. */
export function refusals(plans: CompressPlan[]): { why: string; names: string[] }[] {
  const found = new Map<string, string[]>();
  for (const plan of plans) {
    if (plan.compression || !plan.refused) continue;
    const why = plan.refused;
    found.set(why, [...(found.get(why) ?? []), plan.name]);
  }
  return [...found.entries()].map(([why, names]) => ({ why, names }));
}

export function runText(run: CompressRun): string {
  if (run.state === "working") return `Compressing… ${count.format(run.done)} of ${scans(run.total)} done`;
  const failed = run.failures.length;
  return `Compressed ${scans(run.done)}${failed ? `; ${count.format(failed)} not` : ""}.`;
}
