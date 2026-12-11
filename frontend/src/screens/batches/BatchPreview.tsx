// A batch previewed beside the Batches list (2026-12): a summary, not a drawing. Its lowest remaining
// life and which scan and check give it (the scan a link that previews it), its scans split by
// remaining life level, the lowest life per check across the batch, how many are up to date or need
// assessing, when it was last assessed and made. Assess, Export, Share, Delete and Open act on it.
import { Share2, Trash2, X } from "lucide-react";
import { useState } from "react";

import type { Schemas } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { lowestPerCheck, type BatchEntry } from "../scanList/lists";
import { CHECK_NAME, CheckBars, LEVEL_TEXT } from "../scanList/ScanPreview";
import { ShareDialog } from "../share/ShareDialog";
import { DeleteBatch } from "./BatchDialogs";
import { BatchExport } from "./BatchExport";

type Summary = Schemas["BatchSummary"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const day = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

/** How a batch stands, in a few words, and its chip's style. */
export function batchState(s: Summary | null, n: number): { text: string; style: string } {
  if (!s || n === 0) return { text: "Empty", style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.failed) return { text: `${count.format(s.failed)} failed`, style: "bg-rl-red-soft text-rl-red" };
  if (s.no_inputs === s.scans) return { text: "No inputs yet", style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.not_assessed + s.no_inputs === s.scans) return { text: `${count.format(s.scans)} not assessed`, style: "bg-muted text-ink-2 shadow-[inset_0_0_0_1px_var(--border)]" };
  if (s.needs_assessing) return { text: `${count.format(s.needs_assessing)} need assessing`, style: "bg-warning text-warning-foreground" };
  return { text: "Up to date", style: "bg-ok-soft text-ok" };
}

export function SplitBar({ summary: s, className }: { summary: Summary; className?: string }) {
  const rest = s.scans - s.red - s.amber - s.ok;
  const parts: [number, string][] = [
    [s.red, "bg-rl-red"],
    [s.amber, "bg-rl-amber"],
    [s.ok, "bg-rl-ok"],
    [rest, "bg-line-strong"],
  ];
  return (
    <span className={cn("flex gap-0.5 overflow-hidden rounded-[2px]", className)} role="img" aria-label={`${s.red} red, ${s.amber} amber, ${s.ok} ok, ${rest} without an answer`}>
      {parts.map(([n, colour]) => n > 0 && <span key={colour} className={cn("h-full", colour)} style={{ flex: `${n} 1 0`, minWidth: 3 }} />)}
    </span>
  );
}

export function BatchPreview(props: {
  entry: BatchEntry;
  limits: Schemas["RemainingLifeLimits"];
  onClose: () => void;
  onPickScan: (scanId: string) => void;
  onChanged: () => void;
  go: (to: string) => void;
}) {
  const { entry, limits, onClose, onPickScan, onChanged, go } = props;
  const { batch, group } = entry;
  const [dialog, setDialog] = useState<"share" | "delete" | null>(null);
  const s = group?.summary ?? null;
  const rows = group?.rows ?? [];
  const lowest = s?.lowest ?? null;
  const lowestRow = lowest ? rows.find((r) => r.scan.id === lowest.scan_id) : undefined;
  const lowestCheck = lowestRow ? [...lowestRow.checks].filter((c) => c.ran && c.remaining_life_years != null).sort((a, b) => a.remaining_life_years! - b.remaining_life_years!)[0] : undefined;
  const assessed = rows.reduce((latest, r) => (r.assessment && r.assessment.created_at > latest ? r.assessment.created_at : latest), "");
  const engines = new Set(rows.flatMap((r) => (r.assessment ? [r.assessment.engine_version] : [])));
  const rest = s ? s.scans - s.red - s.amber - s.ok : 0;
  const upToDate = s ? s.scans - s.needs_assessing - s.no_inputs : 0;

  return (
    <aside aria-label={`Preview of ${batch.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-5 overflow-y-auto border-l bg-surface p-4">
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="t-label">Batch</div>
          <div className="truncate font-semibold" title={batch.name}>
            {batch.name}
          </div>
          {batch.description && <div className="truncate text-xs text-muted-foreground">{batch.description}</div>}
        </div>
        <Button variant="ghost" size="icon" className="size-7" title="Close the preview" onClick={onClose}>
          <X />
        </Button>
      </div>

      {lowest ? (
        <div>
          <div className="flex items-baseline gap-2">
            <span className={cn("font-mono text-3xl font-medium", LEVEL_TEXT[lowest.level ?? ""] ?? "")}>{years.format(lowest.remaining_life_years)}</span>
            <span className="text-muted-foreground">years</span>
            <span className="text-xs text-muted-foreground">lowest in the batch{lowestCheck && ` · ${CHECK_NAME[lowestCheck.check] ?? lowestCheck.check}`}</span>
          </div>
          <button type="button" onClick={() => onPickScan(lowest.scan_id)} className="max-w-full truncate text-left text-xs text-link hover:underline" title={`Preview ${lowest.name}`}>
            {lowest.name}
          </button>
        </div>
      ) : (
        <p className="text-muted-foreground">{rows.length ? "No answers yet: no scan in it has been assessed." : "No scans in it yet."}</p>
      )}

      {s && s.scans > 0 && (
        <div>
          <div className="t-label mb-2">{count.format(s.scans)} scans by remaining life</div>
          <SplitBar summary={s} className="h-2" />
          <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-2">
            <Key colour="bg-rl-red" text={`below ${limits.red_below} y`} n={s.red} />
            <Key colour="bg-rl-amber" text={`${limits.red_below}–${limits.amber_below} y`} n={s.amber} />
            <Key colour="bg-rl-ok" text={`${limits.amber_below} y and over`} n={s.ok} />
            {rest > 0 && <Key colour="bg-line-strong" text="no answer" n={rest} />}
          </div>
        </div>
      )}

      {lowest && (
        <div>
          <div className="t-label mb-2">Lowest in the batch, per check</div>
          <CheckBars checks={lowestPerCheck(rows)} scale={limits.amber_below} />
        </div>
      )}

      <dl className="grid grid-cols-[112px_1fr] gap-x-3 gap-y-2 text-[13px]">
        <dt className="t-label pt-0.5">State</dt>
        <dd>
          {s ? `${count.format(upToDate)} of ${count.format(s.scans)} up to date` : "empty"}
          {s && s.needs_assessing > 0 && <span className="text-rl-amber"> · {count.format(s.needs_assessing)} need assessing</span>}
          {s && s.no_inputs > 0 && <span className="text-muted-foreground"> · {count.format(s.no_inputs)} without inputs</span>}
        </dd>
        <dt className="t-label pt-0.5">Assessed</dt>
        <dd>{assessed ? `${day.format(new Date(assessed))}${engines.size === 1 ? ` · engine ${[...engines][0]}` : engines.size > 1 ? ` · ${engines.size} engine versions` : ""}` : <span className="text-muted-foreground">not yet</span>}</dd>
        <dt className="t-label pt-0.5">Last activity</dt>
        <dd>{day.format(new Date(entry.activity))}</dd>
        <dt className="t-label pt-0.5">Made</dt>
        <dd>{day.format(new Date(batch.created_at))}</dd>
      </dl>

      <div className="mt-auto flex flex-wrap items-center gap-2">
        {s && s.needs_assessing > 0 && (
          <Button variant="outline" size="sm" onClick={() => go(`/batches/${batch.id}?assess=1`)}>
            Assess {count.format(s.needs_assessing)}
          </Button>
        )}
        <BatchExport batch={batch} disabled={rows.length === 0} />
        <Button variant="outline" size="sm" disabled={rows.length === 0} onClick={() => setDialog("share")}>
          <Share2 />
          Share…
        </Button>
        <Button variant="ghost" size="icon" className="size-8 text-muted-foreground hover:text-destructive" title="Delete the batch…" onClick={() => setDialog("delete")}>
          <Trash2 />
        </Button>
        <Button size="sm" className="ml-auto" onClick={() => go(`/batches/${batch.id}`)}>
          Open batch
        </Button>
      </div>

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

function Key({ colour, n, text }: { colour: string; n: number; text: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 whitespace-nowrap">
      <span className={cn("size-2 rounded-[2px]", colour)} />
      {text} · <b className="font-mono font-medium tabular-nums">{count.format(n)}</b>
    </span>
  );
}
