// How much of the scan is valid against its reading limits, and why the rest isn't.
import type { ReadingSummary } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { cn } from "@/lib/utils";

const count = new Intl.NumberFormat("en-GB");
const pct = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 3 });

export function Cleanliness({ summary }: { summary: ReadingSummary }) {
  const share = (n: number) => (summary.total ? `${pct.format((100 * n) / summary.total)}%` : "–");
  const rows: [string, number][] = [
    ["No reading (missing or 0)", summary.excluded.no_reading],
    ["Negative", summary.excluded.negative],
    ["Above the upper limit", summary.excluded.above_limit],
    ["Below the min real value", summary.excluded.below_min_real],
  ];
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" title="Valid readings against the reading limits">
          <span className={cn("font-semibold tabular-nums", summary.low_valid_share && "text-destructive")}>
            {pct.format(summary.valid_pct)}%
          </span>
          <span className="text-muted-foreground">valid</span>
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80">
        <p className="mb-2 font-medium">Readings</p>
        {summary.low_valid_share && (
          <p className="mb-2 text-destructive">Under half the readings are valid: check the file and the limits.</p>
        )}
        <dl className="grid grid-cols-[1fr_auto_auto] gap-x-3 gap-y-1 tabular-nums">
          <dt>Valid</dt>
          <dd className="text-right">{count.format(summary.valid)}</dd>
          <dd className="text-right text-muted-foreground">{share(summary.valid)}</dd>
          {rows.map(([label, n]) => (
            <div key={label} className="contents text-muted-foreground">
              <dt>{label}</dt>
              <dd className="text-right">{count.format(n)}</dd>
              <dd className="text-right">{share(n)}</dd>
            </div>
          ))}
          <dt className="border-t pt-1">Total</dt>
          <dd className="border-t pt-1 text-right">{count.format(summary.total)}</dd>
          <dd className="border-t pt-1" />
        </dl>
        {summary.valid_min_mm !== null && (
          <p className="mt-3 text-muted-foreground tabular-nums">
            Valid readings {mm.format(summary.valid_min_mm)}–{mm.format(summary.valid_max_mm ?? 0)} mm, mean{" "}
            {mm.format(summary.valid_mean_mm ?? 0)} mm
          </p>
        )}
      </PopoverContent>
    </Popover>
  );
}
