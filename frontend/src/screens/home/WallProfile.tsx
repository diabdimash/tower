// The Local metal loss card's drawing (Home design, 2026-12): a length of the pipe wall cut along the
// scan through the window that governs a scan's lowest answer, drawn as an engineering section. The
// inner face is the window's axial profile (the thinnest valid reading at each position along it), the
// radial scale exaggerated and saying by how much. Dimensions: t where the wall is sound, t_mm at the
// thinnest reading, t_min (the thickness the check requires) as a centre line. A probe walks the
// profile and reads the wall where it stands; it plays until paused.
import { useEffect, useId, useState } from "react";

import type { WindowView } from "@/api/client";

const LX0 = 30;
const LW = 164;
const LR = LX0 + LW;
const LT = 30;       // the outside face
const STEPS = 160;   // the probe's steps along the window

const one = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const two = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export type Probe = { at: number; playing: boolean };

/** The probe's place along the window (0 to 1) and whether it walks; ticks while playing. */
export function useProbe(): [Probe, () => void] {
  const [probe, setProbe] = useState<Probe>({ at: 0.45, playing: true });
  useEffect(() => {
    if (!probe.playing) return;
    const timer = setInterval(() => setProbe((p) => ({ ...p, at: p.at >= 1 ? 0 : Math.min(1, p.at + 1 / STEPS) })), 120);
    return () => clearInterval(timer);
  }, [probe.playing]);
  return [probe, () => setProbe((p) => ({ ...p, playing: !p.playing }))];
}

export function wallGeometry(view: WindowView) {
  const known = view.axial_profile.flatMap((t, i) => (t == null ? [] : [{ i, t }]));
  const n = view.axial_profile.length;
  const maxT = Math.max(...known.map((k) => k.t));
  const sr = 84 / maxT;
  const x = (i: number) => LX0 + (i / Math.max(n - 1, 1)) * LW;
  const y = (t: number) => LT + t * sr;
  const mm = view.readings.axial_mm;
  const span = (mm[mm.length - 1] ?? 0) - (mm[0] ?? 0);
  const exaggeration = span > 0 ? sr / (LW / span) : 1;
  const thinnest = known.reduce((a, b) => (b.t < a.t ? b : a), known[0]!);
  return { known, n, sr, x, y, mm, exaggeration, thinnest };
}

export function WallProfile({ view, tmin, probe }: { view: WindowView; tmin: number | null; probe: Probe }) {
  const id = useId().replace(/:/g, "");
  if (!view.axial_profile.some((t) => t != null)) return null;
  const g = wallGeometry(view);
  const pts = g.known.map((k) => [g.x(k.i), g.y(k.t)] as const);
  const first = pts[0]!;
  const last = pts[pts.length - 1]!;
  const hatch = `M${LX0} ${LT}L${LR} ${LT}L` + [...pts].reverse().map(([a, b]) => `${a.toFixed(1)} ${b.toFixed(1)}`).join("L") + "Z";
  const ymin = tmin != null ? g.y(tmin) : null;
  const xt = g.x(g.thinnest.i);
  const yt = g.y(g.thinnest.t);
  const side = xt > LX0 + LW * 0.6 ? -1 : 1;   // t_mm's dimension beside the thinnest reading, away from the edge

  // the probe, between two known readings
  const u = probe.at * (g.known.length - 1);
  const k0 = Math.min(Math.floor(u), g.known.length - 2);
  const f = g.known.length > 1 ? u - k0 : 0;
  const a = g.known[Math.max(k0, 0)]!;
  const b = g.known[Math.max(k0, 0) + (g.known.length > 1 ? 1 : 0)]!;
  const pi = a.i + (b.i - a.i) * f;
  const pt = a.t + (b.t - a.t) * f;
  const px = g.x(pi);
  const py = g.y(pt);

  const ar = `url(#${id}ar)`;
  return (
    <div className="grid grid-cols-[minmax(0,1fr)_86px] items-center gap-3">
      <svg className="flaw" viewBox="0 0 206 160" role="img" aria-label={`The wall along the scan through window ${view.window_num}, radial scale exaggerated ${Math.round(g.exaggeration)} times`}>
        <defs>
          <pattern id={`${id}hx`} width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1="0" y1="0" x2="0" y2="5" className="hl" />
          </pattern>
          <marker id={`${id}ar`} viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M0 1L8 4L0 7z" className="ah" />
          </marker>
        </defs>
        <path d={hatch} fill={`url(#${id}hx)`} />
        <line className="sf" x1={LX0} x2={LR} y1={LT} y2={LT} />
        <polyline className="sf" fill="none" points={pts.map(([p, q]) => `${p.toFixed(1)},${q.toFixed(1)}`).join(" ")} />
        <Break x={LX0} y0={LT} y1={first[1]} />
        <Break x={LR} y0={LT} y1={last[1]} />
        {ymin != null && (
          <>
            <line className="cl" x1={LX0} x2={LR} y1={ymin} y2={ymin} />
            <Sym x={LX0 + 5} y={ymin - 4} s="t" sub="min" anchor="start" />
          </>
        )}
        <line className="ext" x1={6} y1={LT} x2={LX0 - 2} y2={LT} />
        <line className="ext" x1={6} y1={first[1]} x2={LX0 - 2} y2={first[1]} />
        <line className="dm" x1={10} y1={LT} x2={10} y2={first[1]} markerStart={ar} markerEnd={ar} />
        <Sym x={4} y={(LT + first[1]) / 2 + 3} s="t" />
        <line className="ext" x1={xt} y1={yt} x2={xt + side * 14} y2={yt} />
        <line className="dm" x1={xt + side * 10} y1={LT} x2={xt + side * 10} y2={yt} markerStart={ar} markerEnd={ar} />
        <Sym x={xt + side * 13} y={(LT + yt) / 2 + 12} s="t" sub="mm" anchor={side > 0 ? "start" : "end"} />
        <line className="pr" x1={px} x2={px} y1={LT - 8} y2={py} />
        <circle className="prd" cx={px} cy={py} r={2.5} />
        <text className="ax" x={LX0} y={156}>
          Radial scale ×{Math.round(g.exaggeration)}
        </text>
        <text className="ax" x={side > 0 ? LR : LX0} y={LT - 6} textAnchor={side > 0 ? "end" : "start"}>
          Outside
        </text>
      </svg>
      <div className="self-center">
        <dl className="dv">
          <dt>t</dt>
          <dd>{one.format(pt)}</dd>
          <dt>
            t<sub>mm</sub>
          </dt>
          <dd>{one.format(g.thinnest.t)}</dd>
          {tmin != null && (
            <>
              <dt>
                t<sub>min</sub>
              </dt>
              <dd>{one.format(tmin)}</dd>
            </>
          )}
        </dl>
        <div className="dvu">mm</div>
      </div>
    </div>
  );
}

/** Where the probe stands along the scan, in metres. */
export function probeMetres(view: WindowView, probe: Probe): string {
  const mm = view.readings.axial_mm;
  if (!mm.length) return "–";
  const u = probe.at * (mm.length - 1);
  const i = Math.min(Math.floor(u), mm.length - 2);
  const v = mm.length > 1 ? mm[i]! + (mm[i + 1]! - mm[i]!) * (u - i) : mm[0]!;
  return `${two.format(v / 1000)} m`;
}

function Break({ x, y0, y1 }: { x: number; y0: number; y1: number }) {
  const h = y1 - y0;
  return <path className="brk" d={`M${x} ${y0.toFixed(1)}l-3 ${(h * 0.3).toFixed(1)}l6 ${(h * 0.4).toFixed(1)}l-3 ${(h * 0.3).toFixed(1)}`} />;
}

function Sym({ x, y, s, sub, anchor = "middle" }: { x: number; y: number; s: string; sub?: string; anchor?: "start" | "middle" | "end" }) {
  return (
    <text className="sym lbl" x={x} y={y} textAnchor={anchor}>
      {s}
      {sub && (
        <tspan className="sub" dy={2.5}>
          {sub}
        </tspan>
      )}
    </text>
  );
}
