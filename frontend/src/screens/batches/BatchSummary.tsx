// How the batch stands, in one line under its header: its scans as a bar coloured by state (the same
// colours as the batch preview and the state chips), each state's count, and the batch's lowest
// remaining life with its scan. Clicking a state's count or its part of the bar filters the table;
// clicking it again clears the filter.
import type { BatchSummary as Summary, RemainingLifeLimits } from "@/api/client";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { STATE_BAR } from "./BatchPreview";
import type { Show } from "./tableState";

const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

type Props = { summary: Summary; limits: RemainingLifeLimits; show: Show | null; onShow: (show: Show | null) => void; onOpenLowest: () => void };

export function BatchSummary({ summary: s, show, onShow, onOpenLowest }: Props) {
  const upToDate = s.scans - s.needs_assessing - s.no_inputs;
  const n = (k: string) => (k === "up_to_date" ? upToDate : (s[k as keyof Summary] as number));
  const parts = STATE_BAR.filter(([k]) => n(k) > 0);
  const pick = (k: string) => onShow(show === k ? null : (k as Show));
  const lowest = s.lowest;
  return (
    <section aria-label="How the batch stands" className="flex flex-col gap-3">
      <span className="flex h-2.5 w-full gap-0.5 overflow-hidden rounded-[2px]" role="img" aria-label={parts.map(([k, text]) => `${n(k)} ${text}`).join(", ")}>
        {parts.map(([k, text, colour]) => (
          <button
            key={k}
            type="button"
            className={cn("h-full", colour, show && show !== k && "opacity-30")}
            style={{ flex: `${n(k)} 1 0`, minWidth: 6 }}
            title={`${n(k)} ${n(k) === 1 ? "scan" : "scans"} ${text}: show only these`}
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
              title={show === k ? "Show every scan" : "Show only these scans"}
              className={cn("inline-flex items-center gap-1.5 rounded-[4px] px-1.5 py-0.5 whitespace-nowrap text-ink-2 hover:bg-hover", show === k && "bg-accent text-foreground ring-1 ring-link/40")}
            >
              <span className={cn("size-2 rounded-[2px]", colour)} />
              <b className="font-mono font-medium tabular-nums">{n(k)}</b> {text}
            </button>
          ))}
        </span>
        {lowest && (
          <p className="ml-auto text-[13px] text-ink-2">
            Lowest{" "}
            <b className={cn("font-mono font-medium tabular-nums", lowest.level && LEVEL_STYLE[lowest.level].ink)}>{one.format(lowest.remaining_life_years)} y</b>
            {" · "}
            <button type="button" className="text-link hover:underline" onClick={onOpenLowest} title="Open its results">
              {lowest.name}
            </button>
            {lowest.state !== "up_to_date" && <span className="text-muted-foreground"> ({lowest.state === "stale" ? "changed since" : lowest.state.replace("_", " ")})</span>}
          </p>
        )}
      </div>
    </section>
  );
}
