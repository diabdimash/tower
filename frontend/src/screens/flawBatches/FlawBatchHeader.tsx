// The flaw batch screen's header: its name and count, Assess, Add flaws, New flaw, the exports, the More
// menu, and how it stands: its flaws as one bar by state (each part filtering the table) and its lowest.
import { Loader2, ListPlus, MoreHorizontal, Pencil, Play, Plus, RefreshCw, Share2, Trash2 } from "lucide-react";
import { useState } from "react";

import { startFlawBatchExport, type FlawBatch, type FlawRow } from "@/api/client";
import { Crumbs } from "@/components/Crumbs";
import { MenuItem } from "@/components/MenuItem";
import { PinButton } from "@/components/RowButtons";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { plural } from "@/lib/format";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { BatchExport } from "../batches/BatchExport";
import { flawExportName } from "../batches/exportName";
import { STATE_LABEL } from "../flaws/flawText";
import { planText } from "./flawBatch";
import type { FlawDialog } from "./FlawBatchScreenDialogs";

const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
/** The flaws as one bar, a colour per state (as the corrosion batch's bar and the state chips). */
const FLAW_STATE_BAR: [FlawRow["state"], string, string][] = [
  ["up_to_date", "up to date", "bg-ok"],
  ["stale", "changed since", "bg-warning-foreground"],
  ["older_engine", "older engine", "bg-[#d9a441]"],
  ["never", "not assessed", "bg-line-strong"],
  ["not_ready", "not ready", "bg-hover shadow-[inset_0_0_0_1px_var(--border)]"],
];

export function FlawBatchHeader(props: {
  batch: FlawBatch | null;
  rows: FlawRow[] | null;
  going: boolean;            // being assessed
  show: FlawRow["state"] | null;
  onShow: (show: FlawRow["state"] | null) => void;
  onAssess: () => void;
  onDialog: (dialog: FlawDialog) => void;
  onReadAgain: () => void;   // the flaws, with their histogram sources
  onOpenFlaw: (flawId: string) => void;
  go: (to: string) => void;
}) {
  const { batch, rows, going, show, onDialog } = props;
  const [menu, setMenu] = useState(false);
  const all = rows ?? [];
  const plan = planText(all);
  const lowest = all.reduce<FlawRow | null>((best, r) => {
    const life = r.answer?.remaining_life_years;
    return life != null && (!best || life < best.answer!.remaining_life_years!) ? r : best;
  }, null);
  const counts = Object.fromEntries(FLAW_STATE_BAR.map(([k]) => [k, all.filter((r) => r.state === k).length])) as Record<FlawRow["state"], number>;
  const parts = FLAW_STATE_BAR.filter(([k]) => counts[k] > 0);
  const pick = (k: FlawRow["state"]) => props.onShow(show === k ? null : k);

  return (
    <header className="z-20 shrink-0 border-b bg-surface">
      <div className="flex h-14 items-center gap-2 px-5 pt-2 text-[15px]">
        <Crumbs trail={[["Flaw batches", "/flaw-batches"]]} current={batch?.name ?? "Opening…"} title={batch?.description ?? batch?.name} go={props.go} />
        {batch && (
          <>
            <Button variant="ghost" size="icon" className="size-7" title="Rename" onClick={() => onDialog("rename")}>
              <Pencil className="size-3.5" />
            </Button>
            <PinButton kind="flawBatches" id={batch.id} name={batch.name} className="size-7" />
            <span className="min-w-0 truncate text-[13px] text-muted-foreground tabular-nums" title={batch.description ?? undefined}>
              {rows ? plural(all.length, "flaw") : ""}
              {batch.description ? ` · ${batch.description}` : ""}
            </span>
          </>
        )}
        <div className="ml-auto flex items-center gap-1">
          <Button disabled={!rows || going || plan.count === 0} title={going ? "Being assessed" : plan.title} onClick={props.onAssess}>
            {going ? <Loader2 className="animate-spin" /> : <Play />}
            {going ? "Assessing…" : plan.count ? `Assess ${plan.count}` : "Assess"}
          </Button>
          <Button variant="outline" disabled={!batch} onClick={() => onDialog("add")} title="Add flaws from the flaw list">
            <ListPlus />
            Add flaws
          </Button>
          <Button variant="outline" disabled={!batch} onClick={() => onDialog("new")} title="Make a flaw in this flaw batch">
            <Plus />
            New flaw
          </Button>
          {batch && (
            <BatchExport
              batch={batch}
              disabled={!rows || all.length === 0}
              start={startFlawBatchExport}
              nameFor={flawExportName}
              title="Export to Excel: the MATLAB output sheet and v1's summary, then each flaw's state, inputs and histogram"
            />
          )}
          <Button variant="outline" disabled={!batch || !rows || rows.length === 0} title="Export the flaw batch as a .flaw package, to import on another machine" onClick={() => onDialog("share")}>
            <Share2 />
            <span className="max-xl:hidden">Export…</span>
          </Button>
          <Popover open={menu} onOpenChange={setMenu}>
            <PopoverTrigger asChild>
              <Button variant="ghost" size="icon" title="More" disabled={!batch}>
                <MoreHorizontal />
              </Button>
            </PopoverTrigger>
            <PopoverContent align="end" className="w-64 p-1">
              <MenuItem onClick={() => (setMenu(false), props.onReadAgain())}>
                <RefreshCw />
                Read again, with the histogram sources
              </MenuItem>
              <MenuItem danger disabled={going} onClick={() => (setMenu(false), onDialog("delete"))}>
                <Trash2 />
                Delete the flaw batch…
              </MenuItem>
            </PopoverContent>
          </Popover>
        </div>
      </div>
      {rows && all.length > 0 && (
        <section aria-label="How the flaw batch stands" className="flex flex-col gap-3 px-5 pt-3 pb-4">
          <span className="flex h-2.5 w-full gap-0.5 overflow-hidden rounded-[2px]" role="img" aria-label={parts.map(([k, text]) => `${counts[k]} ${text}`).join(", ")}>
            {parts.map(([k, text, colour]) => (
              <button
                key={k}
                type="button"
                className={cn("h-full", colour, show && show !== k && "opacity-30")}
                style={{ flex: `${counts[k]} 1 0`, minWidth: 6 }}
                title={`${plural(counts[k], "flaw")} ${text}: show only these`}
                onClick={() => pick(k)}
              />
            ))}
          </span>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
            <span className="-ml-1.5 flex flex-wrap items-center gap-x-1 gap-y-1 text-[13px]">
              {parts.map(([k, text, colour]) => (
                <button
                  key={k}
                  type="button"
                  aria-pressed={show === k}
                  onClick={() => pick(k)}
                  title={show === k ? "Show every flaw" : "Show only these flaws"}
                  className={cn("inline-flex items-center gap-1.5 rounded-[4px] px-1.5 py-0.5 whitespace-nowrap text-ink-2 hover:bg-hover", show === k && "bg-accent text-foreground ring-1 ring-link/40")}
                >
                  <span className={cn("size-2 rounded-[2px]", colour)} />
                  <b className="font-mono font-medium tabular-nums">{counts[k]}</b> {text}
                </button>
              ))}
            </span>
            {lowest && (
              <p className="ml-auto text-[13px] text-ink-2">
                Lowest{" "}
                <b className={cn("font-mono font-medium tabular-nums", lowest.answer?.level && LEVEL_STYLE[lowest.answer.level].ink)}>
                  {lifeFormat.format(lowest.answer!.remaining_life_years!)} y
                </b>
                {" · "}
                <button type="button" className="text-link hover:underline" onClick={() => props.onOpenFlaw(lowest.id)} title="Open its answer">
                  {lowest.name}
                </button>
                {lowest.state !== "up_to_date" && <span className="text-muted-foreground"> ({STATE_LABEL[lowest.state].toLowerCase()})</span>}
              </p>
            )}
          </div>
        </section>
      )}
    </header>
  );
}
