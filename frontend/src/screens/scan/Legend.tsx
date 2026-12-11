// The thickness bands on one row: each its colour, its share of nominal, and the share of the valid
// readings in it (its range in mm and the count on hover), then the readings the limits exclude and
// those missing. All from the backend.
import type { ReadingSummary } from "@/api/client";
import { cn } from "@/lib/utils";

const count = new Intl.NumberFormat("en-GB");
const mm = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const pct = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });

/** "below 60%" reads "<60%", "60-82%" reads "60–82%". */
export function shortBand(name: string): string {
  return name.replace(/^below\s*/i, "<").replace(/(\d)\s*-\s*(\d)/, "$1–$2");
}

/** A share of all, as a whole percent; under 1% says "<1%", none says "0". */
export function share(n: number, of: number): string {
  if (n === 0 || of === 0) return "0";
  const p = (100 * n) / of;
  return p < 1 ? "<1%" : `${pct.format(p)}%`;
}

/** swatch: a colour for each reading class instead of the grid's (the 3D view's stronger ones). */
export function Legend({ summary, swatch }: { summary: ReadingSummary; swatch?: (code: number) => string }) {
  const excluded = summary.excluded.negative + summary.excluded.above_limit + summary.excluded.below_min_real;
  const valid = summary.bands.reduce((n, b) => n + b.count, 0);
  return (
    <div className="flex h-8 shrink-0 items-center gap-3.5 overflow-hidden border-b bg-surface px-3 text-xs whitespace-nowrap">
      {summary.nominal_mm === null ? (
        <span className="text-muted-foreground">No nominal wall thickness, so no thickness bands: set one under Limits.</span>
      ) : (
        <>
          <span className="t-label shrink-0" title="Each reading as a share of the nominal wall; the figure after each is the share of the valid readings in it">
            Of nominal
          </span>
          {summary.bands.map((band) => (
            <span
              key={band.code}
              className={cn("flex shrink-0 items-center gap-1.5", band.count === 0 && "opacity-45")}
              title={`${band.name} of nominal${band.low_mm !== null && band.high_mm !== null ? `: ${mm.format(band.low_mm)}–${mm.format(band.high_mm)} mm` : ""} · ${count.format(band.count)} readings`}
            >
              <span className={`rc-${band.code} size-3 rounded-[3px] border border-black/10`} style={swatch ? { background: swatch(band.code) } : undefined} />
              <span className="font-medium tabular-nums">{shortBand(band.name)}</span>
              <span className="text-muted-foreground tabular-nums">{share(band.count, valid)}</span>
            </span>
          ))}
        </>
      )}
      <span className="ml-auto flex shrink-0 items-center gap-1.5 text-muted-foreground" title={`Negative, above the upper limit, or below the min real value: ${count.format(excluded)} readings`}>
        <span className="rc-1 size-3 rounded-[3px] border border-black/10" style={swatch ? { background: swatch(1) } : undefined} />
        excluded <span className="tabular-nums">{count.format(excluded)}</span>
      </span>
      <span className="shrink-0 text-muted-foreground" title="Missing, or 0">
        no reading <span className="tabular-nums">{count.format(summary.excluded.no_reading)}</span>
      </span>
    </div>
  );
}
