// A batch previewed beside the Batches list. A line says how many scans are assessed and how many need
// assessing, with Assess, over a bar of its scans coloured by state; failed scans and scans without
// inputs are named under it. Then its five scans with the lowest remaining life, each with the check
// that sets it; clicking one previews that scan. The buttons share the batch as a package (labelled
// Export), write its workbook, delete it or open it.
import { Share2, Trash2, X } from "lucide-react";
import { useState } from "react";

import type { Schemas } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import type { BatchEntry } from "../scanList/lists";
import { CHECK_NAME, LEVEL_TEXT } from "@/lib/checks";
import { PreviewActions } from "../scanList/ScanPreview";
import { ShareDialog } from "../share/ShareDialog";
import { DeleteBatch } from "./BatchDialogs";
import { BatchExport } from "./BatchExport";

type Summary = Schemas["BatchSummary"];

const count = new Intl.NumberFormat("en-GB");
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** How a batch stands, in a few words, and its chip's style. */
export function batchState(s: Summary | null, n: number): { text: string; style: string } {
  if (!s || n === 0) return { text: "Empty", style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.failed) return { text: `${count.format(s.failed)} failed`, style: "bg-rl-red-soft text-rl-red" };
  if (s.no_inputs === s.scans) return { text: "No inputs yet", style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.not_assessed + s.no_inputs === s.scans) return { text: `${count.format(s.scans)} not assessed`, style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.needs_assessing) return { text: `${count.format(s.needs_assessing)} need assessing`, style: "bg-warning text-warning-foreground" };
  return { text: "Up to date", style: "bg-ok-soft text-ok" };
}

export function BatchPreview(props: {
  entry: BatchEntry;
  limits: Schemas["RemainingLifeLimits"];
  onClose: () => void;
  onPickScan: (scanId: string) => void;
  onChanged: () => void;
  go: (to: string) => void;
}) {
  const { entry, onClose, onPickScan, onChanged, go } = props;
  const { batch, group } = entry;
  const [dialog, setDialog] = useState<"share" | "delete" | null>(null);
  const s = group?.summary ?? null;
  const rows = group?.rows ?? [];
  const n = s?.scans ?? 0;
  const answered = s ? s.red + s.amber + s.ok : 0;
  const lowestScans = rows
    .filter((r) => r.lowest_remaining_life_years != null)
    .sort((a, b) => a.lowest_remaining_life_years! - b.lowest_remaining_life_years!)
    .slice(0, 5);
  const open = () => go(`/batches/${batch.id}`);
  const assess = () => go(`/batches/${batch.id}?assess=1`);

  return (
    <aside aria-label={`Preview of ${batch.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-5 overflow-y-auto border-l bg-surface p-5">
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="text-xs text-muted-foreground">Batch</div>
          <h2 className="mt-1 text-base leading-snug font-semibold break-words" title={batch.name}>
            {batch.name}
          </h2>
          {batch.description && <div className="truncate text-xs text-muted-foreground">{batch.description}</div>}
        </div>
        <Button variant="ghost" size="icon" className="size-7" title="Close the preview" onClick={onClose}>
          <X />
        </Button>
      </div>

      {!s || n === 0 ? (
        <p className="text-muted-foreground">No scans in it yet.</p>
      ) : (
        <>
          <section className="flex flex-col gap-2 border-t pt-4">
            <div className="flex items-center gap-3">
              <p className="min-w-0 flex-1 text-[13px]">
                <b className="font-medium">
                  {count.format(answered)} of {count.format(n)}
                </b>{" "}
                assessed
                {s.needs_assessing > 0 && <span className="text-rl-amber"> · {count.format(s.needs_assessing)} need assessing</span>}
              </p>
              {s.needs_assessing > 0 && (
                <Button size="sm" variant="outline" className="shrink-0" onClick={assess}>
                  Assess {count.format(s.needs_assessing)}
                </Button>
              )}
            </div>
            <StateBar summary={s} />
            {(s.failed > 0 || s.no_inputs > 0) && (
              <p className="flex flex-wrap gap-x-3 text-xs text-muted-foreground">
                {s.failed > 0 && (
                  <button type="button" className="text-rl-red hover:underline" onClick={open}>
                    {count.format(s.failed)} failed: see why
                  </button>
                )}
                {s.no_inputs > 0 && (
                  <button type="button" className="text-link hover:underline" onClick={open}>
                    {count.format(s.no_inputs)} without inputs: set them
                  </button>
                )}
              </p>
            )}
          </section>

          <section className="flex flex-col gap-1 border-t pt-4">
            <h3 className="mb-1 text-xs font-medium text-ink-2">Lowest remaining life</h3>
            {lowestScans.length ? (
              <table className="w-full table-fixed text-[13px]">
                <tbody>
                  {lowestScans.map((r) => {
                    const check = r.lowest_check;
                    return (
                      <tr key={r.scan.id} className="cursor-pointer border-b last:border-b-0 hover:bg-hover" title={`Preview ${r.scan.name}`} onClick={() => onPickScan(r.scan.id)}>
                        <td className="truncate py-1.5 pr-2 text-link">{r.scan.name}</td>
                        <td className="w-[76px] truncate py-1.5 text-xs text-muted-foreground">{check ? (CHECK_NAME[check] ?? check) : ""}</td>
                        <td className={cn("w-[60px] py-1.5 text-right font-mono font-medium tabular-nums", LEVEL_TEXT[r.lowest_level ?? ""])}>{years.format(r.lowest_remaining_life_years!)} y</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            ) : (
              <p className="text-xs text-muted-foreground">No answers yet: no scan in it has been assessed.</p>
            )}
            {answered > lowestScans.length && (
              <button type="button" className="self-start text-xs text-link hover:underline" onClick={open}>
                All {count.format(answered)} in the batch →
              </button>
            )}
          </section>
        </>
      )}

      <PreviewActions
        primary={
          <Button size="sm" className="w-full" onClick={open}>
            Open batch
          </Button>
        }
      >
        <BatchExport batch={batch} disabled={rows.length === 0} inRow />
        <Button variant="outline" size="sm" disabled={rows.length === 0} onClick={() => setDialog("share")}>
          <Share2 />
          Export…
        </Button>
        <Button variant="outline" size="sm" className="hover:text-destructive" title="Delete the batch…" onClick={() => setDialog("delete")}>
          <Trash2 />
          Delete…
        </Button>
      </PreviewActions>

      {dialog === "share" && <ShareDialog what={{ batch_id: batch.id }} sharing={{ batchName: batch.name, scanName: null, count: rows.length, selection: false }} onClose={() => setDialog(null)} />}
      {dialog === "delete" && (
        <DeleteBatch
          batch={batch}
          onClose={() => setDialog(null)}
          onDeleted={() => {
            setDialog(null);
            onClose();
            onChanged();
          }}
        />
      )}
    </aside>
  );
}

export const STATE_BAR: [keyof Summary | "up_to_date", string, string][] = [
  ["up_to_date", "up to date", "bg-ok"],
  ["stale", "changed since", "bg-warning-foreground"],
  ["older_engine", "older engine", "bg-[#d9a441]"],
  ["failed", "failed", "bg-rl-red"],
  ["not_assessed", "not assessed", "bg-line-strong"],
  ["no_inputs", "no inputs", "bg-hover shadow-[inset_0_0_0_1px_var(--border)]"],
];

/** The batch's scans as one bar, a colour per state (as the Scans table's state chips), with a key. */
function StateBar({ summary: s }: { summary: Summary }) {
  const upToDate = s.scans - s.needs_assessing - s.no_inputs;
  const n = (k: (typeof STATE_BAR)[number][0]) => (k === "up_to_date" ? upToDate : (s[k] as number));
  const shown = STATE_BAR.filter(([k]) => n(k) > 0);
  return (
    <div className="flex flex-col gap-1.5">
      <span className="flex h-2.5 gap-0.5 overflow-hidden rounded-[2px]" role="img" aria-label={shown.map(([k, text]) => `${n(k)} ${text}`).join(", ")}>
        {shown.map(([k, text, colour]) => (
          <span key={k} className={cn("h-full", colour)} style={{ flex: `${n(k)} 1 0`, minWidth: 4 }} title={`${count.format(n(k))} ${n(k) === 1 ? "scan" : "scans"} ${text}`} />
        ))}
      </span>
      <span className="flex flex-wrap gap-x-3 gap-y-0.5 text-xs text-ink-2">
        {shown.map(([k, text, colour]) => (
          <span key={k} className="inline-flex items-center gap-1.5 whitespace-nowrap">
            <span className={cn("size-2 rounded-[2px]", colour)} />
            {text} <b className="font-mono font-medium tabular-nums">{count.format(n(k))}</b>
          </span>
        ))}
      </span>
    </div>
  );
}
