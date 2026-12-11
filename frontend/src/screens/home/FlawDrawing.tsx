// The Fatigue card's drawing (Home design, 2026-12): a flaw in a length of the wall as an engineering
// section, read as the engine reads it (sketchGeometry.ts): a surface crack (EXT, INT, PLT) is a
// half-ellipse a deep and 2c long at its face; an embedded one's (EMB, EPL) a is its full height, its
// near edge p from the surface. The wall always fills the drawing's height, the same at every year.
// Along the wall the scale is the same unless the longest the crack gets (`longest`, its length at
// failure) would not fit; then the length is drawn shorter and the drawing says by how much depth is
// exaggerated, as the corrosion drawing does for its radial scale. The crack as it is now (`now`, as it grows year by year) is solid and its dimensions follow it; as it
// started, dashed, with a faint front at each year it has grown through; red once it fails. An embedded crack grows about its centre.
import { useId } from "react";

const VBW = 206;
const VBH = 160;
const X0 = 30;
const W = 164;
const HMAX = 100;
const CX = X0 + W / 2;
const R = X0 + W;
const FIT = 2.4;   // the wall is at least 2.4 crack lengths long, so the dimensions and labels clear

const FACES: Record<string, [string, string]> = {
  EXT: ["Outside", "Inside"],
  INT: ["Outside", "Inside"],
  EMB: ["Outside", "Inside"],
  PLT: ["Surface", "Back face"],
  EPL: ["Surface", "Back face"],
};

export type FlawShape = { a: number; twoC: number; p: number; wall: number; location: string };
export type CrackSize = { a: number; twoC: number };

export function FlawDrawing({ shape, now: grown, longest, fronts = [], failed = false }: { shape: FlawShape; now?: CrackSize; longest?: number; fronts?: CrackSize[]; failed?: boolean }) {
  const id = useId().replace(/:/g, "");
  const { wall: B, location: k } = shape;
  const a = grown?.a ?? shape.a;
  const twoC = grown?.twoC ?? shape.twoC;
  const emb = k === "EMB" || k === "EPL";
  const S = HMAX / B;   // depth: the wall fills the height
  const SX = Math.min(S, W / (FIT * Math.max(longest ?? 0, shape.twoC, twoC)));   // along the wall
  const exaggerated = S / SX;
  const h = B * S;
  const T = 30 + (HMAX - h) / 2;
  const Bt = T + h;
  const cm = shape.p + shape.a / 2;   // an embedded crack's centre, from the top face; it grows about it
  const p = cm - a / 2;

  const geo = (depth: number, length: number) => {
    const rx = (length / 2) * SX;
    if (emb) return { rx, ry: (depth / 2) * S, cy: T + cm * S };
    if (k === "INT") return { rx, ry: depth * S, cy: Bt };
    return { rx, ry: depth * S, cy: T };
  };
  const now = geo(a, twoC);
  const start = grown ? geo(shape.a, shape.twoC) : null;
  const et = emb ? now.cy - now.ry : k === "INT" ? now.cy - now.ry : T;
  const eb = emb ? now.cy + now.ry : k === "INT" ? Bt : T + now.ry;
  const top = k === "EXT" || k === "PLT";
  const dy = top ? T - 16 : Bt + 20;
  const ey0 = emb ? now.cy : k === "INT" ? Bt : T;
  const ey1 = top ? T - 20 : Bt + 24;
  const bad = failed || (emb ? a + 2 * p >= B : a >= B);
  const showP = emb && p * S > 12;
  const [faceTop, faceBottom] = FACES[k] ?? FACES.EXT!;
  const ar = `url(#${id}ar)`;
  const xl = Math.max(X0, CX - now.rx);   // the crack's ends, as far as the drawing shows
  const xr = Math.min(R, CX + now.rx);
  const xa = Math.min(CX + now.rx, R - 22);   // where a's dimension stands

  return (
    <svg className="flaw" viewBox={`0 0 ${VBW} ${VBH}`} role="img" aria-label={`${emb ? "An embedded" : "A surface"} crack in a ${B} mm wall: a ${a} mm, 2c ${twoC} mm${emb ? `, p ${p} mm` : ""}${grown ? `; it started at a ${shape.a} mm, 2c ${shape.twoC} mm, dashed` : ""}`}>
      <defs>
        <pattern id={`${id}hx`} width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="5" className="hl" />
        </pattern>
        <marker id={`${id}ar`} viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M0 1L8 4L0 7z" className="ah" />
        </marker>
        <clipPath id={`${id}clip`}>
          <rect x={X0} y={T} width={W} height={h} />
        </clipPath>
      </defs>
      <rect x={X0} y={T} width={W} height={h} fill={`url(#${id}hx)`} />
      <g clipPath={`url(#${id}clip)`}>
        <ellipse className="crf" cx={CX} cy={now.cy} rx={now.rx} ry={now.ry} />
        {fronts.map((f, j) => {
          const e = geo(f.a, f.twoC);
          return <ellipse key={j} className="bm" cx={CX} cy={e.cy} rx={e.rx} ry={e.ry} />;
        })}
        {start && <ellipse className="cr0" cx={CX} cy={start.cy} rx={start.rx} ry={start.ry} />}
        <ellipse className={bad ? "cr crit" : "cr"} cx={CX} cy={now.cy} rx={now.rx} ry={now.ry} />
      </g>
      <line className="sf" x1={X0} x2={R} y1={T} y2={T} />
      <line className="sf" x1={X0} x2={R} y1={Bt} y2={Bt} />
      <path className="brk" d={`M${X0} ${T}l-3 ${(h * 0.3).toFixed(1)}l6 ${(h * 0.4).toFixed(1)}l-3 ${(h * 0.3).toFixed(1)}M${R} ${T}l-3 ${(h * 0.3).toFixed(1)}l6 ${(h * 0.4).toFixed(1)}l-3 ${(h * 0.3).toFixed(1)}`} />

      <line className="dm" x1={10} x2={10} y1={T} y2={Bt} markerStart={ar} markerEnd={ar} />
      <line className="ext" x1={6} x2={X0 - 2} y1={T} y2={T} />
      <line className="ext" x1={6} x2={X0 - 2} y1={Bt} y2={Bt} />
      <text className="sym lbl" x={5} y={T + h / 2 + 3} textAnchor="middle">
        B
      </text>

      {emb && <line className="cl" x1={Math.max(X0, CX - now.rx - 5)} x2={Math.min(R, CX + now.rx + 5)} y1={now.cy} y2={now.cy} />}
      <line className="cl" x1={CX} x2={CX} y1={emb || k === "INT" ? et - 5 : T - 4} y2={emb || k !== "INT" ? eb + 5 : Bt + 4} />

      {showP && (
        <g>
          <line className="dm" x1={Math.max(xl - 9, 14)} x2={Math.max(xl - 9, 14)} y1={T} y2={et} markerStart={ar} markerEnd={ar} />
          <line className="ext" x1={Math.max(xl - 12, 11)} x2={CX} y1={et} y2={et} />
          <text className="sym lbl" x={Math.max(xl - 13, 13)} y={(T + et) / 2 + 3} textAnchor="end">
            p
          </text>
        </g>
      )}
      <line className="ext" x1={CX} x2={xa + 12} y1={et} y2={et} />
      <line className="ext" x1={CX} x2={xa + 12} y1={eb} y2={eb} />
      <line className="dm" x1={xa + 9} x2={xa + 9} y1={et} y2={eb} markerStart={ar} markerEnd={ar} />
      <text className="sym lbl" x={xa + 13} y={(et + eb) / 2 + 3} textAnchor="start">
        a
      </text>
      <line className="ext" x1={xl} x2={xl} y1={ey0} y2={ey1} />
      <line className="ext" x1={xr} x2={xr} y1={ey0} y2={ey1} />
      <line className="dm" x1={xl} x2={xr} y1={dy} y2={dy} markerStart={xl > X0 ? ar : undefined} markerEnd={xr < R ? ar : undefined} />
      <text className="sym lbl" x={CX} y={dy - 4} textAnchor="middle">
        2c
      </text>

      {exaggerated > 1.05 && (
        <text className="ax" x={X0} y={VBH - 4}>
          Depth scale ×{exaggerated < 10 ? exaggerated.toFixed(1) : Math.round(exaggerated)}
        </text>
      )}
      <text className="ax" x={R} y={T - 5} textAnchor="end">
        {faceTop}
      </text>
      <text className="ax" x={R} y={Bt + 11} textAnchor="end">
        {faceBottom}
      </text>
    </svg>
  );
}
