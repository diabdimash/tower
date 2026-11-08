// How the batch stands, above its table: how many scans' lowest remaining
// life falls in each level (the backend's), how many answers are stale, by an
// older engine or failed, and how many scans have none; and the batch's
// lowest. Each count filters the table; choosing it again clears the filter.
import type { BatchSummary as Summary, RemainingLifeLimits } from "@/api/client";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import type { Show } from "./tableState";

const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

type Props = { summary: Summary; limits: RemainingLifeLimits; show: Show | null; onShow: (show: Show | null) => void; onOpenLowest: () => void };

export function BatchSummary({ summary, limits, show, onShow, onOpenLowest }: Props) {
  const levels = [
    { key: "red", n: summary.red, text: `below ${limits.red_below} years` },
    { key: "amber", n: summary.amber, text: `below ${limits.amber_below} years` },
    { key: "ok", n: summary.ok, text: `${limits.amber_below} years or more` },
  ] as const;
  const states = [
    { key: "stale", n: summary.stale, text: "stale" },
    { key: "older_engine", n: summary.older_engine, text: "by an older engine" },
    { key: "failed", n: summary.failed, text: "failed" },
    { key: "not_assessed", n: summary.not_assessed, text: "not assessed" },
    { key: "no_inputs", n: summary.no_inputs, text: "without inputs" },
  ] as const;
  const lowest = summary.lowest;
  return (
    <section aria-label="How the batch stands" className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg border bg-surface px-3 py-2">
      <div className="flex flex-wrap items-center gap-1.5">
        {levels.map(({ key, n, text }) => {
          const { chip, Icon } = LEVEL_STYLE[key];
          return (
            <Count key={key} active={show === key} disabled={n === 0} onClick={() => onShow(show === key ? null : key)} className={chip}>
              <Icon className="size-3.5" />
              <b className="tabular-nums">{n}</b> {text}
            </Count>
          );
        })}
      </div>
      <div className="flex flex-wrap items-center gap-1.5">
        {states
          .filter(({ n }) => n > 0)
          .map(({ key, n, text }) => (
            <Count
              key={key}
              active={show === key}
              onClick={() => onShow(show === key ? null : key)}
              className={key === "failed" ? "bg-destructive/10 text-destructive" : key === "stale" ? "bg-warning text-warning-foreground" : "bg-muted text-muted-foreground"}
            >
              <b className="tabular-nums">{n}</b> {text}
            </Count>
          ))}
        {summary.needs_assessing === 0 && summary.scans > 0 && summary.no_inputs === 0 && (
          <span className="text-xs text-muted-foreground">every answer up to date</span>
        )}
      </div>
      {lowest && (
        <p className="ml-auto text-sm">
          Lowest{" "}
          <b className={cn("tabular-nums", lowest.level && LEVEL_STYLE[lowest.level].ink)}>{one.format(lowest.remaining_life_years)} years</b>,{" "}
          <button type="button" className="hover:underline" onClick={onOpenLowest} title="Open its results">
            {lowest.name}
          </button>
          {lowest.state !== "up_to_date" && <span className="text-muted-foreground"> ({lowest.state === "stale" ? "stale" : lowest.state.replace("_", " ")})</span>}
        </p>
      )}
    </section>
  );
}

function Count(props: { active: boolean; disabled?: boolean; onClick: () => void; className: string; children: React.ReactNode }) {
  const { active, disabled, onClick, className, children } = props;
  return (
    <button
      type="button"
      aria-pressed={active}
      disabled={disabled}
      onClick={onClick}
      title={active ? "Show every scan" : "Show only these scans"}
      className={cn(
        "inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs whitespace-nowrap disabled:opacity-50",
        className,
        active && "ring-2 ring-ring",
      )}
    >
      {children}
    </button>
  );
}
