// The thickness bands with their range in mm and how many valid readings
// fall in each, then the readings the limits exclude. All from the backend.
import type { ReadingSummary } from "@/api/client";

const count = new Intl.NumberFormat();
const mm = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 });

/** swatch: a colour for each reading class instead of the grid's (the 3D view's stronger ones). */
export function Legend({ summary, swatch }: { summary: ReadingSummary; swatch?: (code: number) => string }) {
  const excluded = summary.excluded.negative + summary.excluded.above_limit + summary.excluded.below_min_real;
  return (
    <div className="flex min-h-9 shrink-0 flex-wrap items-center gap-x-3 gap-y-1 border-b bg-surface px-3 py-1.5 text-xs">
      {summary.nominal_mm === null ? (
        <span className="text-muted-foreground">
          No nominal wall thickness, so no thickness bands: set one under Limits.
        </span>
      ) : (
        summary.bands.map((band) => (
          <span key={band.code} className="flex items-center gap-1.5" title={`${band.name} of nominal`}>
            <span className={`rc-${band.code} size-3 rounded-[3px] border border-black/10`} style={swatch ? { background: swatch(band.code) } : undefined} />
            <span className="font-medium">{band.name}</span>
            {band.low_mm !== null && band.high_mm !== null && (
              <span className="text-muted-foreground tabular-nums">
                {mm.format(band.low_mm)}–{mm.format(band.high_mm)} mm
              </span>
            )}
            <span className="text-muted-foreground tabular-nums">· {count.format(band.count)}</span>
          </span>
        ))
      )}
      <span className="ml-auto flex items-center gap-1.5 text-muted-foreground" title="Negative, above the upper limit, or below the min real value">
        <span className="rc-1 size-3 rounded-[3px] border border-black/10" style={swatch ? { background: swatch(1) } : undefined} />
        excluded · <span className="tabular-nums">{count.format(excluded)}</span>
      </span>
      <span className="text-muted-foreground" title="Missing, or 0">
        no reading · <span className="tabular-nums">{count.format(summary.excluded.no_reading)}</span>
      </span>
    </div>
  );
}
