// A flaw batch's flaws as a table, in two views: their answers (and v1's, for flaws imported from v1)
// or their inputs and histogram. A click selects a row, Shift-click a range; a double-click opens it.
import type { FlawRow, FlawSourceCheck } from "@/api/client";
import { OpenButton } from "@/components/RowButtons";
import { cn } from "@/lib/utils";

import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { FlawStateChip } from "../flaws/FlawStateChip";
import { crackText, failureLabel, histogramText, stateWhy, weldText } from "../flaws/flawText";

const lifeFormat = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const mmFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });

export function FlawBatchTable(props: {
  shown: { row: FlawRow; n: number }[];   // n: its place in the batch's order
  all: FlawRow[];
  chosen: FlawRow[];
  selected: Set<string>;
  view: "answers" | "inputs";
  lowestFirst: boolean;
  sources: FlawSourceCheck[] | "checking" | null;
  onLowestFirst: () => void;
  onToggleAll: () => void;
  onPick: (id: string, shift: boolean) => void;
  onOpen: (flawId: string) => void;
}) {
  const { shown, all, chosen, selected, view, lowestFirst, sources, onOpen } = props;
  const anyV1 = all.some((r) => r.v1);
  const toggleAll = props.onToggleAll;
  const pickRow = props.onPick;
  return (
    <div className="overflow-hidden rounded-md border bg-surface">
      <table className="w-full table-fixed text-[13px]">
        <colgroup>
          <col className="w-10" />
          <col className="w-10" />
          <col />
          <col className="w-32" />
          {view === "answers" ? (
            <>
              <col className="w-28" />
              <col className="w-40" />
              <col className="w-44 max-xl:hidden" />
              {anyV1 && <col className="w-20" />}
            </>
          ) : (
            <>
              <col className="w-48" />
              <col className="w-40" />
              <col className="w-20" />
              <col className="w-56" />
            </>
          )}
        </colgroup>
        <thead className="text-left text-xs text-muted-foreground">
          <tr className="h-10 border-b">
            <th className="px-3">
              <input
                type="checkbox"
                aria-label="Select every flaw"
                checked={chosen.length === all.length}
                ref={(el) => {
                  if (el) el.indeterminate = chosen.length > 0 && chosen.length < all.length;
                }}
                onChange={toggleAll}
              />
            </th>
            <th className="px-2 text-right font-medium">#</th>
            <th className="px-3 font-medium">Name</th>
            <th className="px-3 font-medium">State</th>
            {view === "answers" ? (
              <>
                <th className="px-3 text-right font-medium">
                  <button type="button" className={cn("hover:text-foreground", lowestFirst && "text-foreground")} title="Lowest first" onClick={props.onLowestFirst}>
                    Life, y{lowestFirst ? " ↑" : ""}
                  </button>
                </th>
                <th className="px-3 font-medium">Ends by</th>
                <th className="px-3 font-medium max-xl:hidden">Assessed</th>
                {anyV1 && <th className="px-3 text-right font-medium">v1, y</th>}
              </>
            ) : (
              <>
                <th className="px-3 font-medium">Weld · where</th>
                <th className="px-3 text-right font-medium">a · 2c · p, mm</th>
                <th className="px-3 text-right font-medium">B, mm</th>
                <th className="px-3 font-medium">Histogram</th>
              </>
            )}
          </tr>
        </thead>
        <tbody>
          {shown.map(({ row, n }) => (
            <tr
              key={row.id}
              className="group h-9 cursor-pointer border-b last:border-0 select-none hover:bg-hover aria-selected:bg-accent/60"
              aria-selected={selected.has(row.id)}
              title={`Double-click to open ${row.name}`}
              onClick={(e) => {
                if (!(e.target as HTMLElement).closest("input, button, a, select")) pickRow(row.id, e.shiftKey);
              }}
              onDoubleClick={(e) => {
                if (!(e.target as HTMLElement).closest("input, button, a, select")) onOpen(row.id);
              }}
            >
              <td className="px-3" onClick={(e) => e.stopPropagation()}>
                <input type="checkbox" aria-label={`Select ${row.name}`} checked={selected.has(row.id)} onChange={() => undefined} onClick={(e) => pickRow(row.id, e.shiftKey)} />
              </td>
              <td className="px-2 text-right font-mono text-xs text-muted-foreground tabular-nums">{n}</td>
              <td className="px-3" title={row.preset ? `${row.name}\nFilled from ${row.preset.name}` : row.name}>
                <span className="flex min-w-0 items-center gap-2">
                  <span className="min-w-0 truncate">{row.name}</span>
                  {row.preset && <span className="min-w-0 truncate text-xs text-muted-foreground">{row.preset.name}</span>}
                  <span className="flex-1" />
                  <OpenButton label={`Open ${row.name}`} onOpen={() => onOpen(row.id)} />
                </span>
              </td>
              <td className="px-3" title={stateWhy(row) || undefined}>
                <FlawStateChip state={row.state} />
              </td>
              {view === "answers" ? (
                <>
                  <td className={cn("px-3 text-right font-mono tabular-nums", row.answer?.level ? LEVEL_STYLE[row.answer.level].ink : "text-muted-foreground")}>
                    {row.answer?.remaining_life_years == null ? "–" : lifeFormat.format(row.answer.remaining_life_years)}
                  </td>
                  <td className="truncate px-3 text-ink-2">{row.answer ? failureLabel(row.answer.failure_mode) : "–"}</td>
                  <td className="truncate px-3 text-muted-foreground max-xl:hidden">{row.answer ? when.format(new Date(row.answer.created_at)) : "–"}</td>
                  {anyV1 && (
                    <td className="px-3 text-right font-mono text-muted-foreground tabular-nums">
                      {row.v1?.remaining_life_years != null ? lifeFormat.format(row.v1.remaining_life_years) : "–"}
                    </td>
                  )}
                </>
              ) : (
                <>
                  <td className="truncate px-3 text-ink-2">{weldText(row)}</td>
                  <td className="px-3 text-right font-mono whitespace-nowrap tabular-nums">{crackText(row)}</td>
                  <td className="px-3 text-right font-mono tabular-nums">{row.wall_thickness_mm == null ? "–" : mmFormat.format(row.wall_thickness_mm)}</td>
                  <td className="truncate px-3 text-ink-2" title={row.histogram?.source}>
                    {Array.isArray(sources) && sources.find((x) => x.flaw_id === row.id)?.check.state === "differs" && (
                      <span className="mr-1 rounded-[2px] bg-warning px-1 text-xs text-warning-foreground" title="Its source now gives other bins">
                        changed
                      </span>
                    )}
                    {histogramText(row.histogram)}
                  </td>
                </>
              )}
            </tr>
          ))}
          {shown.length === 0 && (
            <tr>
              <td colSpan={9} className="py-8 text-center text-muted-foreground">
                No flaw here matches.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
