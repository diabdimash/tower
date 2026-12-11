// A flaw batch previewed beside the Flaw batches list, as a batch is beside Batches: how many of its
// flaws are assessed and how many need it, with Assess, over a bar of its flaws coloured by state;
// then its five lowest flaws by remaining life with how each ends, a row previewing its flaw. Export,
// Delete and Open act on the flaw batch.
import { Share2, Trash2, X } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { failureLabel, type FlawSummary } from "../flaws/flawText";
import type { FlawBatchEntry } from "../flaws/flawLists";
import { PreviewActions } from "../scanList/ScanPreview";
import { ShareDialog } from "../share/ShareDialog";
import { DeleteFlawBatch } from "./FlawBatchDialogs";
import { LEVEL_TEXT } from "@/lib/checks";

const count = new Intl.NumberFormat("en-GB");
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** How a flaw batch stands, in a few words, and its chip's style (as a batch's on Batches). */
export function flawBatchState(s: FlawSummary | null, n: number): { text: string; style: string } {
  const quiet = "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]";
  if (!s || n === 0) return { text: "Empty", style: quiet };
  if (s.not_ready === s.flaws) return { text: "Not ready", style: quiet };
  if (s.never + s.not_ready === s.flaws) return { text: `${count.format(s.flaws)} not assessed`, style: quiet };
  if (s.needs_assessing) return { text: `${count.format(s.needs_assessing)} need assessing`, style: "bg-warning text-warning-foreground" };
  return { text: "Up to date", style: "bg-ok-soft text-ok" };
}

/** The flaws as one bar, a colour per state (as the flaw batch screen's bar and the state chips). */
const STATE_BAR: [keyof FlawSummary | "up_to_date", string, string][] = [
  ["up_to_date", "up to date", "bg-ok"],
  ["stale", "changed since", "bg-warning-foreground"],
  ["older_engine", "older engine", "bg-[#d9a441]"],
  ["never", "not assessed", "bg-line-strong"],
  ["not_ready", "not ready", "bg-hover shadow-[inset_0_0_0_1px_var(--border)]"],
];

export function FlawBatchPreview(props: { entry: FlawBatchEntry; onClose: () => void; onPickFlaw: (id: string) => void; onChanged: () => void; go: (to: string) => void }) {
  const { entry, onClose, onPickFlaw, onChanged, go } = props;
  const { batch, group } = entry;
  const [dialog, setDialog] = useState<"share" | "delete" | null>(null);
  const s = group?.summary ?? null;
  const rows = group?.rows ?? [];
  const n = s?.flaws ?? 0;
  const answered = s ? s.red + s.amber + s.ok : 0;
  const lowest = rows
    .filter((r) => r.answer?.remaining_life_years != null)
    .sort((a, b) => a.answer!.remaining_life_years! - b.answer!.remaining_life_years!)
    .slice(0, 5);
  const open = () => go(`/flaw-batches/${batch.id}`);

  return (
    <aside aria-label={`Preview of ${batch.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-5 overflow-y-auto border-l bg-surface p-5">
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="text-xs text-muted-foreground">Flaw batch</div>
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
        <p className="text-muted-foreground">No flaws in it yet.</p>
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
                <Button size="sm" variant="outline" className="shrink-0" onClick={() => go(`/flaw-batches/${batch.id}?assess=1`)}>
                  Assess {count.format(s.needs_assessing)}
                </Button>
              )}
            </div>
            <StateBar summary={s} />
            {s.not_ready > 0 && (
              <button type="button" className="self-start text-xs text-link hover:underline" onClick={open}>
                {count.format(s.not_ready)} without inputs or a histogram: set them
              </button>
            )}
          </section>

          <section className="flex flex-col gap-1 border-t pt-4">
            <h3 className="mb-1 text-xs font-medium text-ink-2">Lowest remaining life</h3>
            {lowest.length ? (
              <table className="w-full table-fixed text-[13px]">
                <tbody>
                  {lowest.map((r) => (
                    <tr key={r.id} className="cursor-pointer border-b last:border-b-0 hover:bg-hover" title={`Preview ${r.name}`} onClick={() => onPickFlaw(r.id)}>
                      <td className="truncate py-1.5 pr-2 text-link">{r.name}</td>
                      <td className="w-[96px] truncate py-1.5 text-xs text-muted-foreground">{failureLabel(r.answer!.failure_mode)}</td>
                      <td className={cn("w-[60px] py-1.5 text-right font-mono font-medium tabular-nums", LEVEL_TEXT[r.level ?? ""])}>{years.format(r.answer!.remaining_life_years!)} y</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p className="text-xs text-muted-foreground">No answers yet: no flaw in it has been assessed.</p>
            )}
            {answered > lowest.length && (
              <button type="button" className="self-start text-xs text-link hover:underline" onClick={open}>
                All {count.format(answered)} in the flaw batch →
              </button>
            )}
          </section>
        </>
      )}

      <PreviewActions
        primary={
          <Button size="sm" className="w-full" onClick={open}>
            Open flaw batch
          </Button>
        }
      >
        <Button variant="outline" size="sm" disabled={rows.length === 0} onClick={() => setDialog("share")}>
          <Share2 />
          Export…
        </Button>
        <Button variant="outline" size="sm" className="hover:text-destructive" title="Delete the flaw batch…" onClick={() => setDialog("delete")}>
          <Trash2 />
          Delete…
        </Button>
      </PreviewActions>

      {dialog === "share" && (
        <ShareDialog
          what={{ batch_id: batch.id }}
          sharing={{ batchName: batch.name, scanName: rows.length === 1 ? rows[0]!.name : null, count: rows.length, selection: false, kind: "flaw" }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === "delete" && (
        <DeleteFlawBatch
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

function StateBar({ summary: s }: { summary: FlawSummary }) {
  const upToDate = s.flaws - s.stale - s.older_engine - s.never - s.not_ready;
  const n = (k: (typeof STATE_BAR)[number][0]) => (k === "up_to_date" ? upToDate : (s[k] as number));
  const shown = STATE_BAR.filter(([k]) => n(k) > 0);
  return (
    <div className="flex flex-col gap-1.5">
      <span className="flex h-2.5 gap-0.5 overflow-hidden rounded-[2px]" role="img" aria-label={shown.map(([k, text]) => `${n(k)} ${text}`).join(", ")}>
        {shown.map(([k, text, colour]) => (
          <span key={k} className={cn("h-full", colour)} style={{ flex: `${n(k)} 1 0`, minWidth: 4 }} title={`${count.format(n(k))} ${n(k) === 1 ? "flaw" : "flaws"} ${text}`} />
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
