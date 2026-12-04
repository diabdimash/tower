// The crack drawn to scale in a length of the wall, beside the crack's inputs,
// so a wrong a, 2c, p or location shows before anything runs; with a/B and
// a/2c, and what can't be right about it.
import { CircleAlert } from "lucide-react";
import { useId } from "react";

import { crackSketch, type CrackShape } from "./sketchGeometry";

const f = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const r3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });

export function CrackSketch({ shape, caption = true }: { shape: CrackShape; caption?: boolean }) {
  const s = crackSketch(shape);
  const clip = useId();
  const { wall, crack } = s;
  const label = "fill-muted-foreground text-[10px]";
  return (
    <figure className="flex flex-col gap-1">
      <svg
        viewBox={`0 0 ${s.width} ${s.height}`}
        className="w-full"
        role="img"
        aria-label={`The crack in the wall, to scale: a ${f.format(shape.a)} mm, 2c ${f.format(shape.twoC)} mm, wall ${f.format(shape.wall)} mm`}
      >
        <defs>
          <clipPath id={clip}>
            <rect x={wall.x} y={wall.y} width={wall.w} height={wall.h} />
          </clipPath>
        </defs>
        <text x={wall.x} y={wall.y - 6} className={label}>
          {s.top}
        </text>
        <text x={wall.x} y={wall.y + wall.h + 14} className={label}>
          {s.bottom}
        </text>
        <rect x={wall.x} y={wall.y} width={wall.w} height={wall.h} className="fill-muted stroke-border" strokeWidth={1} />
        <text x={wall.x + wall.w - 2} y={wall.y - 6} textAnchor="end" className={label}>
          B {f.format(shape.wall)} mm
        </text>
        {crack && (
          <>
            <ellipse
              cx={crack.cx}
              cy={crack.cy}
              rx={crack.rx}
              ry={crack.ry}
              clipPath={`url(#${clip})`}
              className={s.problems.length ? "fill-destructive/70 stroke-destructive" : "fill-foreground/70 stroke-foreground"}
              strokeWidth={1}
            />
            {s.final && (
              <ellipse cx={s.final.cx} cy={s.final.cy} rx={s.final.rx} ry={s.final.ry} clipPath={`url(#${clip})`} className="fill-none stroke-rl-red" strokeWidth={1.25} strokeDasharray="4 3" />
            )}
            {s.embedded && shape.p > 0 && (
              <line x1={crack.cx} x2={crack.cx} y1={wall.y} y2={crack.cy - crack.ry} className="stroke-primary" strokeDasharray="2 2" />
            )}
          </>
        )}
      </svg>
      {caption && <figcaption className="flex flex-wrap gap-x-4 text-xs text-muted-foreground tabular-nums">
        <span title="Crack depth over wall thickness">a/B {s.aOverB === null ? "–" : r3.format(s.aOverB)}</span>
        <span title="Crack depth over crack length">a/2c {s.aOver2c === null ? "–" : r3.format(s.aOver2c)}</span>
        {s.embedded && <span className="text-link">p {f.format(shape.p)} mm, dashed</span>}
        {shape.final && <span className="text-rl-red">at failure, dashed</span>}
      </figcaption>}
      {s.problems.map((p) => (
        <p key={p} className="flex items-start gap-1 text-xs text-destructive">
          <CircleAlert className="mt-px size-3.5 shrink-0" />
          {p}
        </p>
      ))}
    </figure>
  );
}
