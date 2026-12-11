// A window drawn small for a preview, as WindowMap draws it in full: its readings in thickness bands
// (along the scan across, around the pipe down), the axial profile above sharing the along axis and the
// circumferential profile beside it sharing the around axis. Both profiles are the thinnest valid
// reading at each position, so they cross at the window's thinnest reading, which is ringed. SVG, so it
// costs no chart library in the list's chunk.
import type { WindowView } from "@/api/client";

const W = 356;
const H = 236;
const L = 36;             // room for the around axis
const SIDE = 50;          // the circumferential profile's width
const GAP = 6;
const X0 = L;
const X1 = W - SIDE - GAP - 4;
const PT = 6;             // the axial profile's band
const PH = 40;
const MT = PT + PH + GAP; // the map
const MH = 140;

const one = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const whole = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const plain = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0, useGrouping: false });

function fill(code: number): string {
  if (code >= 10 && code <= 16) return `var(--band-${code - 10})`;
  if (code === 9) return "var(--muted-foreground)";
  if (code >= 1 && code <= 3) return "var(--excluded)";
  return "transparent";
}

function scale(v0: number, v1: number, p0: number, p1: number) {
  return (v: number) => p0 + ((v - v0) / (v1 - v0 || 1)) * (p1 - p0);
}

function span(values: (number | null)[]): [number, number] {
  const known = values.filter((v): v is number => v != null);
  const lo = Math.min(...known);
  const hi = Math.max(...known);
  const pad = (hi - lo) * 0.15 || 0.5;
  return [lo - pad, hi + pad];
}

export function WindowSketch({ view }: { view: WindowView }) {
  const r = view.readings;
  const classes = r.classes;
  const n = classes.length;
  const m = classes[0]?.length ?? 0;
  if (!n || !m) return null;
  const cw = (X1 - X0) / n;
  const ch = MH / m;
  const xs = (i: number) => X0 + (i + 0.5) * cw;
  const ys = (j: number) => MT + (j + 0.5) * ch;

  // cells, as vertical runs of one class
  const cells: { x: number; y: number; h: number; code: number }[] = [];
  classes.forEach((col, i) => {
    let j = 0;
    while (j < m) {
      let k = j;
      while (k + 1 < m && col[k + 1] === col[j]) k++;
      cells.push({ x: X0 + i * cw, y: MT + j * ch, h: (k - j + 1) * ch, code: col[j]! });
      j = k + 1;
    }
  });

  const ax = view.axial_profile;
  const circ = view.circumferential_profile;
  const [alo, ahi] = span(ax);
  const ya = scale(alo, ahi, PT + PH, PT);
  const axKnown = ax.filter((v): v is number => v != null);
  const SX0 = X1 + GAP;
  const [clo, chi] = span(circ);
  const xc = scale(clo, chi, SX0, W - 4);
  const thin = r.thinnest;
  const labelStart = thin ? thin.row < n * 0.6 : true;

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="block w-full" role="img" aria-label={`Window ${view.window_num}: its readings in thickness bands, with the thinnest reading ringed`}>
      {cells.map((c, i) => (
        <rect key={i} x={c.x} y={c.y} width={cw + 0.3} height={c.h + 0.3} fill={fill(c.code)} />
      ))}
      <rect x={X0} y={MT} width={X1 - X0} height={MH} fill="none" stroke="var(--line-strong)" />

      <line x1={X0} y1={PT + PH} x2={X1} y2={PT + PH} stroke="var(--line-strong)" />
      <polyline fill="none" stroke="var(--series-1)" strokeWidth={1.5} strokeLinejoin="round" points={ax.flatMap((v, i) => (v == null ? [] : [`${xs(i)},${ya(v)}`])).join(" ")} />
      {axKnown.length > 0 && (
        <g className="fill-muted-foreground font-mono text-[10px]" textAnchor="end">
          <text x={X0 - 4} y={ya(Math.max(...axKnown)) + 3}>{one.format(Math.max(...axKnown))}</text>
          <text x={X0 - 4} y={ya(Math.min(...axKnown)) + 3}>{one.format(Math.min(...axKnown))}</text>
        </g>
      )}

      <line x1={SX0} y1={MT} x2={SX0} y2={MT + MH} stroke="var(--line-strong)" />
      <polyline fill="none" stroke="var(--series-1)" strokeWidth={1.5} strokeLinejoin="round" points={circ.flatMap((v, j) => (v == null ? [] : [`${xc(v)},${ys(j)}`])).join(" ")} />

      {thin && (
        <g>
          <line x1={xs(thin.row)} y1={PT} x2={xs(thin.row)} y2={MT + MH} stroke="var(--muted-foreground)" strokeDasharray="3 2" />
          <line x1={X0} y1={ys(thin.col)} x2={W - 4} y2={ys(thin.col)} stroke="var(--muted-foreground)" strokeDasharray="3 2" />
          <circle cx={xs(thin.row)} cy={ys(thin.col)} r={5} fill="none" stroke="var(--foreground)" strokeWidth={1.6} />
          <text
            x={xs(thin.row) + (labelStart ? 4 : -4)}
            y={ys(thin.col) - 8}
            textAnchor={labelStart ? "start" : "end"}
            className="fill-foreground font-mono text-[10px] font-semibold"
            style={{ paintOrder: "stroke", stroke: "var(--surface)", strokeWidth: 3, strokeLinejoin: "round" }}
          >
            {one.format(thin.mm)} mm
          </text>
        </g>
      )}

      <g className="fill-muted-foreground font-mono text-[10px]">
        {([[0, "start"], [Math.floor(n / 2), "middle"], [n - 1, "end"]] as const).map(([i, anchor]) => (
          <text key={i} x={X0 + i * cw + (anchor === "end" ? cw : 0)} y={MT + MH + 12} textAnchor={anchor}>
            {whole.format(r.axial_mm[i] ?? 0)}
          </text>
        ))}
        <text x={(X0 + X1) / 2} y={MT + MH + 25} textAnchor="middle">along the scan, mm</text>
        <text x={X0 - 4} y={ys(0) + 3} textAnchor="end">{plain.format(r.circumferential_mm[0] ?? 0)}</text>
        <text x={X0 - 4} y={ys(m - 1) + 3} textAnchor="end">{plain.format(r.circumferential_mm[m - 1] ?? 0)}</text>
        <text transform={`translate(${X0 - 26} ${MT + MH / 2}) rotate(-90)`} textAnchor="middle">around, mm</text>
      </g>
    </svg>
  );
}

const EDGES = ["60", "82", "88", "94", "99.5", "105"];

/** The seven bands as a strip, their edges in % of the nominal wall, and the excluded swatch. */
export function BandKey() {
  return (
    <div className="mt-1.5 flex items-start gap-2 text-[11px] text-muted-foreground">
      <div>
        <div className="grid w-[200px] grid-cols-7 gap-px">
          {[0, 1, 2, 3, 4, 5, 6].map((i) => (
            <i key={i} className="block h-2" style={{ background: `var(--band-${i})` }} />
          ))}
        </div>
        <div className="grid w-[200px] grid-cols-7 font-mono text-[10px]">
          {EDGES.map((e) => (
            <span key={e} className="translate-x-1/2 text-center">
              {e}
            </span>
          ))}
        </div>
      </div>
      <span className="whitespace-nowrap">% of nominal</span>
      <span className="flex-1" />
      <span className="inline-flex items-center gap-1 whitespace-nowrap">
        <i className="inline-block size-2" style={{ background: "var(--excluded)" }} />
        excluded
      </span>
    </div>
  );
}
