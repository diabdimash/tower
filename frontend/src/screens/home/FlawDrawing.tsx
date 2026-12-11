// The Fatigue card's drawing (Home design, 2026-12): a flaw in a length of the wall as an engineering
// section, read as the engine reads it (sketchGeometry.ts): a surface crack (EXT, INT, PLT) is a
// half-ellipse a deep and 2c long at its face; an embedded one's (EMB, EPL) a is its full height, its
// near edge p from the surface. Same scale both ways; the wall is long enough for the final crack and
// its labels. The crack as it starts is solid; as it fails, when known, a red dashed outline grown
// about the same centre. Dimensions B, p, a and 2c, with the faces named.
import { useId } from "react";

const VBW = 206;
const VBH = 160;
const X0 = 30;
const W = 164;
const HMAX = 100;
const CX = X0 + W / 2;
const R = X0 + W;
const FIT = 2.4;   // the wall is at least 2.4 final crack lengths long, so labels clear

const FACES: Record<string, [string, string]> = {
  EXT: ["Outside", "Inside"],
  INT: ["Outside", "Inside"],
  EMB: ["Outside", "Inside"],
  PLT: ["Surface", "Back face"],
  EPL: ["Surface", "Back face"],
};

export type FlawShape = { a: number; twoC: number; p: number; wall: number; location: string; final?: { a: number; twoC: number } };

export function FlawDrawing({ shape }: { shape: FlawShape }) {
  const id = useId().replace(/:/g, "");
  const { a, twoC, p, wall: B, location: k } = shape;
  const emb = k === "EMB" || k === "EPL";
  const longest = Math.max(twoC, shape.final?.twoC ?? 0) / 2;
  let S = HMAX / B;
  if (W / S < FIT * longest) S = W / (FIT * longest);
  const h = B * S;
  const T = 30 + (HMAX - h) / 2;
  const Bt = T + h;
  const cm = p + a / 2;   // an embedded crack's centre, from the top face; it grows about it

  const geo = (depth: number, length: number) => {
    const rx = (length / 2) * S;
    if (emb) return { rx, ry: (depth / 2) * S, cy: T + cm * S };
    if (k === "INT") return { rx, ry: depth * S, cy: Bt };
    return { rx, ry: depth * S, cy: T };
  };
  const now = geo(a, twoC);
  const end = shape.final ? geo(shape.final.a, shape.final.twoC) : null;
  const et = emb ? now.cy - now.ry : k === "INT" ? now.cy - now.ry : T;
  const eb = emb ? now.cy + now.ry : k === "INT" ? Bt : T + now.ry;
  const top = k === "EXT" || k === "PLT";
  const dy = top ? T - 16 : Bt + 20;
  const ey0 = emb ? now.cy : k === "INT" ? Bt : T;
  const ey1 = top ? T - 20 : Bt + 24;
  const bad = emb ? a + 2 * p >= B : a >= B;
  const showP = emb && p * S > 12;
  const [faceTop, faceBottom] = FACES[k] ?? FACES.EXT!;
  const ar = `url(#${id}ar)`;

  return (
    <svg className="flaw" viewBox={`0 0 ${VBW} ${VBH}`} role="img" aria-label={`${emb ? "An embedded" : "A surface"} crack in a ${B} mm wall: a ${a} mm, 2c ${twoC} mm${emb ? `, p ${p} mm` : ""}${shape.final ? `; at failure a ${shape.final.a.toFixed(1)} mm, 2c ${shape.final.twoC.toFixed(1)} mm, dashed` : ""}`}>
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
        {end && <ellipse className="crf" cx={CX} cy={end.cy} rx={end.rx} ry={end.ry} />}
        <ellipse className="crf" cx={CX} cy={now.cy} rx={now.rx} ry={now.ry} />
        {end && <ellipse cx={CX} cy={end.cy} rx={end.rx} ry={end.ry} fill="none" stroke="var(--rl-red)" strokeWidth={1.25} strokeDasharray="4 3" />}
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

      {emb && <line className="cl" x1={CX - now.rx - 5} x2={CX + now.rx + 5} y1={now.cy} y2={now.cy} />}
      <line className="cl" x1={CX} x2={CX} y1={emb || k === "INT" ? et - 5 : T - 4} y2={emb || k !== "INT" ? eb + 5 : Bt + 4} />

      {showP && (
        <g>
          <line className="dm" x1={CX - now.rx - 9} x2={CX - now.rx - 9} y1={T} y2={et} markerStart={ar} markerEnd={ar} />
          <line className="ext" x1={CX - now.rx - 12} x2={CX} y1={et} y2={et} />
          <text className="sym lbl" x={CX - now.rx - 13} y={(T + et) / 2 + 3} textAnchor="end">
            p
          </text>
        </g>
      )}
      <line className="ext" x1={CX} x2={CX + now.rx + 12} y1={et} y2={et} />
      <line className="ext" x1={CX} x2={CX + now.rx + 12} y1={eb} y2={eb} />
      <line className="dm" x1={CX + now.rx + 9} x2={CX + now.rx + 9} y1={et} y2={eb} markerStart={ar} markerEnd={ar} />
      <text className="sym lbl" x={CX + now.rx + 13} y={(et + eb) / 2 + 3} textAnchor="start">
        a
      </text>
      <line className="ext" x1={CX - now.rx} x2={CX - now.rx} y1={ey0} y2={ey1} />
      <line className="ext" x1={CX + now.rx} x2={CX + now.rx} y1={ey0} y2={ey1} />
      <line className="dm" x1={CX - now.rx} x2={CX + now.rx} y1={dy} y2={dy} markerStart={ar} markerEnd={ar} />
      <text className="sym lbl" x={CX} y={dy - 4} textAnchor="middle">
        2c
      </text>

      <text className="ax" x={R} y={T - 5} textAnchor="end">
        {faceTop}
      </text>
      <text className="ax" x={R} y={Bt + 11} textAnchor="end">
        {faceBottom}
      </text>
    </svg>
  );
}
