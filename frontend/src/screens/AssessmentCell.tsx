// A scan's newest assessment in a list: its lowest remaining life, coloured by
// level, and whether it is stale; a click opens its results.
import type { AssessmentState } from "@/api/client";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "./assessment/RemainingLife";
import { why } from "./scan/AssessmentBadge";

const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export function AssessmentCell({ state, version, onOpen }: { state: AssessmentState | undefined; version: number; onOpen: () => void }) {
  if (!state) return <span className="text-muted-foreground">–</span>;
  const years = state.lowest_remaining_life_years;
  return (
    <button
      type="button"
      title={`Open its results${state.stale ? `: stale, ${why(state, version)}` : ""}`}
      onClick={(e) => {
        e.stopPropagation();
        onOpen();
      }}
      className="flex items-center gap-2 rounded hover:underline focus-visible:outline-2 focus-visible:outline-ring"
    >
      {years !== null && years !== undefined && (
        <span className={cn("font-medium tabular-nums", state.lowest_level && LEVEL_STYLE[state.lowest_level].ink)}>
          {lifeFormat.format(years)} y
        </span>
      )}
      {state.stale ? (
        <span className="rounded bg-warning px-1.5 py-0.5 text-xs text-warning-foreground">Stale</span>
      ) : (
        <span className="text-muted-foreground">Up to date</span>
      )}
    </button>
  );
}
