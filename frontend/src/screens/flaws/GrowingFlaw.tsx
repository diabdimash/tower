// A flaw in its wall, growing year by year as its assessment found it (Home design): the
// engineering drawing (FlawDrawing), its dimensions beside it as they grow, and a play bar under it.
// Home's Fatigue card shows the latest flaw this way; a flaw's page shows its own, and its charts
// follow the year played. With no growth (not assessed yet) the crack is drawn as it is.
import { Play } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { DRAWING_CSS } from "../home/drawings";
import { FlawDrawing, type FlawShape } from "../home/FlawDrawing";
import { FRAMES, PauseBars, type Growth, type Player } from "./growthPlayer";

const yearsFormat = new Intl.NumberFormat("en-GB", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const ratio = new Intl.NumberFormat("en-GB", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});
const mm = new Intl.NumberFormat("en-GB", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

export const GROWING_CSS = `${DRAWING_CSS}
.dv{display:grid;grid-template-columns:auto auto;gap:4px 12px;margin:0;font:400 11px/14px var(--font-mono)}
.dv dt{font:italic 400 11px/14px var(--font-sans);color:var(--muted-foreground)}
.dv dd{margin:0;text-align:right;color:var(--foreground)}
.dvu{font:400 10px/14px var(--font-mono);color:var(--muted-foreground);text-align:right;margin-top:4px}`;

/** The step of the history shown at a frame, and whether the crack has failed there. */
export function frameAt(
  growth: Growth | null,
  player: Player,
): { at: number | null; failed: boolean } {
  return {
    at: growth ? growth.steps[player.f]! : null,
    failed: growth != null && player.f === FRAMES,
  };
}

export function GrowingFlaw(props: {
  shape: FlawShape;
  growth: Growth | null;
  player: Player;
  onToggle: () => void;
  onSeek?: (frame: number) => void; // a click on the bar picks the year
  end?: (failed: boolean) => ReactNode; // after the bar: the life, or what is missing
  large?: boolean;
}) {
  const { shape, growth, player, onToggle, onSeek, end, large } = props;
  const { at, failed } = frameAt(growth, player);
  const now =
    growth && at != null
      ? { a: growth.a[at]!, twoC: growth.twoC[at]! }
      : undefined;
  const embedded = shape.location === "EMB" || shape.location === "EPL";
  const a = now?.a ?? shape.a;
  const twoC = now?.twoC ?? shape.twoC;
  const p = shape.p + shape.a / 2 - a / 2;

  return (
    <div className="flex flex-col gap-2">
      <style>{GROWING_CSS}</style>
      <div
        className={cn(
          "grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3",
          large && "gap-6 py-2",
        )}
      >
        <div className={cn("min-w-0", large && "mx-auto w-full max-w-[330px]")}>
          <FlawDrawing
            shape={shape}
            now={now}
            longest={growth ? Math.max(...growth.twoC) : undefined}
            fronts={
              growth && at != null
                ? growth.fronts
                    .filter((f) => f.i <= at)
                    .map((f) => ({
                      a: growth.a[f.i]!,
                      twoC: growth.twoC[f.i]!,
                    }))
                : undefined
            }
            failed={failed}
          />
        </div>
        <div className="self-center border-l pl-3">
          <dl className="dv">
            <dt title="Wall thickness">B</dt>
            <dd>{mm.format(shape.wall)}</dd>
            <dt title="Crack depth (embedded: its full height)">a</dt>
            <dd className={cn(failed && "text-rl-red")}>{mm.format(a)}</dd>
            <dt title="Crack length">2c</dt>
            <dd className={cn(failed && "text-rl-red")}>{mm.format(twoC)}</dd>
            <dt title="Embedded: distance from the surface to the crack">p</dt>
            <dd>{embedded ? mm.format(Math.max(0, p)) : "–"}</dd>
            <dt title="How far through the wall">a/B</dt>
            <dd>{ratio.format(a / shape.wall)}</dd>
            <dt title="The crack's aspect">a/2c</dt>
            <dd>{ratio.format(a / twoC)}</dd>
          </dl>
          <div className="dvu">mm</div>
        </div>
      </div>
      <div className="flex items-center gap-2 text-xs whitespace-nowrap">
        {growth && at != null && (
          <>
            <Button
              variant="ghost"
              size="icon"
              className="size-6 [&_svg]:size-3"
              title={player.playing ? "Pause the growth" : "Play the growth"}
              onClick={onToggle}
            >
              {player.playing ? <PauseBars /> : <Play />}
            </Button>
            <span className="font-mono tabular-nums">
              Year {yearsFormat.format(growth.years[at]!)}
            </span>
            <span
              className={cn(
                "h-1 min-w-10 flex-1 overflow-hidden rounded-full bg-hover",
                onSeek && "cursor-pointer",
              )}
              title={onSeek ? "Pick a year" : undefined}
              onClick={
                onSeek
                  ? (e) => {
                      const box = e.currentTarget.getBoundingClientRect();
                      onSeek(((e.clientX - box.left) / box.width) * FRAMES);
                    }
                  : undefined
              }
            >
              <i
                className="block h-full bg-series-1"
                style={{ width: `${(100 * player.f) / FRAMES}%` }}
              />
            </span>
          </>
        )}
        {end?.(failed)}
      </div>
    </div>
  );
}
