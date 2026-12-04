// A scan previewed beside the scan list (M9 slice 3): its lowest remaining life and which check
// gives it, why its answer is stale or failed, a thickness map (the thinnest band in each block, from
// the grid's own reading classes), and its batch, preset, readings and source. Open and Assessment
// take it further.
import { AlertTriangle, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { fetchReadingClasses, fetchReadingSummary, type Schemas } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { LABELS, type InputKey } from "@/screens/assessment/inputFields";

type Row = Schemas["BatchRow"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const CHECK_NAME: Record<string, string> = { collapse: "Collapse", burst: "Burst", cf_bottom: "CF bottom", cf_top: "CF top" };
const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };
const BANDS = ["60–82", "82–88", "88–94", "94–99.5", "99.5–105", "105–200"];

export function ScanPreview(props: {
  row: Row;
  batchName: string | null;
  limits: Schemas["RemainingLifeLimits"];
  onClose: () => void;
  go: (to: string) => void;
}) {
  const { row, batchName, limits, onClose, go } = props;
  const scan = row.scan;
  const [summary, setSummary] = useState<Schemas["ReadingSummary"] | null>(null);

  useEffect(() => {
    const stop = new AbortController();
    setSummary(null);
    fetchReadingSummary(scan.id, null, stop.signal).then(setSummary, () => undefined);
    return () => stop.abort();
  }, [scan.id, scan.fingerprint]);

  const life = row.lowest_remaining_life_years;
  const lowestCheck = [...row.checks].filter((c) => c.ran && c.remaining_life_years != null).sort((a, b) => a.remaining_life_years! - b.remaining_life_years!)[0];
  const levelText = row.lowest_level === "red" ? `Below ${limits.red_below} years` : row.lowest_level === "amber" ? `Below ${limits.amber_below} years` : row.lowest_level === "ok" ? `${limits.amber_below} years or more` : null;
  const why = whyNote(row);

  return (
    <aside aria-label={`Preview of ${scan.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[330px] shrink-0 flex-col gap-4 overflow-y-auto border-l bg-surface p-4">
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="t-label">Preview</div>
          <div className="truncate font-semibold" title={scan.name}>
            {scan.name}
          </div>
        </div>
        <Button variant="ghost" size="icon" className="size-7" title="Close the preview" onClick={onClose}>
          <X />
        </Button>
      </div>

      <div>
        <div className="flex items-baseline gap-2">
          <span className={cn("font-mono text-3xl font-medium", LEVEL_TEXT[row.lowest_level ?? ""] ?? "text-muted-foreground")}>{life == null ? "–" : years.format(life)}</span>
          {life != null && <span className="text-muted-foreground">years</span>}
          {levelText && (
            <span className={cn("rounded-[2px] px-1.5 py-0.5 text-xs", row.lowest_level === "red" ? "bg-rl-red-soft text-rl-red" : row.lowest_level === "amber" ? "bg-rl-amber-soft text-rl-amber" : "bg-ok-soft text-ok")}>{levelText}</span>
          )}
        </div>
        <div className="text-xs text-muted-foreground">{lowestCheck ? `${CHECK_NAME[lowestCheck.check] ?? lowestCheck.check} gives the lowest` : row.state === "no_inputs" ? "No inputs yet" : "Not assessed yet"}</div>
      </div>

      {why && (
        <div className="flex items-start gap-2 rounded-[4px] bg-warning px-3 py-2 text-xs text-warning-foreground">
          <AlertTriangle className="mt-0.5 size-3.5 shrink-0" />
          <span>{why}</span>
        </div>
      )}

      <div>
        <div className="mb-1.5 flex items-baseline">
          <span className="t-label">Thickness map</span>
          <span className="flex-1" />
          <span className="text-[11px] text-muted-foreground">thinnest in each block</span>
        </div>
        <ThicknessMap scanId={scan.id} fingerprint={scan.fingerprint} rows={scan.n_rows} cols={scan.n_cols} />
        <div className="mt-1.5 flex flex-wrap gap-x-2.5 gap-y-1 font-mono text-[11px] text-muted-foreground">
          {BANDS.map((b, i) => (
            <span key={b} className="inline-flex items-center gap-1">
              <i className="inline-block size-2.5 rounded-[2px]" style={{ background: `var(--band-${i + 1})` }} />
              {b}
            </span>
          ))}
        </div>
      </div>

      <dl className="grid grid-cols-[84px_1fr] gap-x-3 gap-y-2 text-[13px]">
        <dt className="t-label pt-0.5">Batch</dt>
        <dd className="truncate">
          {scan.batch_id ? (
            <button type="button" className="hover:underline" onClick={() => go(`/batches/${scan.batch_id}`)}>
              {batchName ?? "its batch"}
            </button>
          ) : (
            <span className="text-muted-foreground">none</span>
          )}
        </dd>
        <dt className="t-label pt-0.5">Preset</dt>
        <dd className="truncate">{row.preset ? `${row.preset.name}${row.changed_from_preset.length ? ` · ${row.changed_from_preset.length} changed` : ""}` : <span className="text-muted-foreground">none</span>}</dd>
        <dt className="t-label pt-0.5">Readings</dt>
        <dd className="font-mono">
          {count.format(scan.n_rows * scan.n_cols)}
          {summary && ` · ${years.format(summary.valid_pct)}% valid`}
        </dd>
        <dt className="t-label pt-0.5">Nominal</dt>
        <dd className="font-mono">{row.inputs ? `${(row.inputs.nominal_wall_in * 25.4).toFixed(3)} mm` : "–"}</dd>
        <dt className="t-label pt-0.5">Source</dt>
        <dd className="truncate" title={scan.source_filename ?? undefined}>
          {scan.source_filename ?? "–"}
        </dd>
      </dl>

      <div className="mt-auto flex gap-2">
        <Button variant="outline" size="sm" onClick={() => go(`/scans/${scan.id}`)}>
          Open readings
        </Button>
        <Button size="sm" className="ml-auto" onClick={() => go(`/scans/${scan.id}/assessment${row.assessment ? "?view=results" : ""}`)}>
          {row.assessment ? "Assessment" : "Set inputs"}
        </Button>
      </div>
    </aside>
  );
}

function whyNote(row: Row): string | null {
  if (row.state === "failed") return `Its last run failed${row.failure ? `: ${row.failure}` : ""}.`;
  if (row.state === "older_engine") return `Assessed by engine ${row.assessment?.engine_version ?? "an older one"}; assess it again for this engine's answer.`;
  if (row.state !== "stale") return null;
  if (row.inputs_cleared) return "Stale: its inputs were cleared since it was assessed.";
  const parts: string[] = [];
  if (row.changed_inputs.length) parts.push(`${row.changed_inputs.length} ${row.changed_inputs.length === 1 ? "input" : "inputs"} changed (${row.changed_inputs.slice(0, 3).map((k) => LABELS[k as InputKey] ?? k).join(", ")}${row.changed_inputs.length > 3 ? ", …" : ""})`);
  if (row.assessment?.readings_changed) parts.push("its readings were saved again");
  return `Stale: ${parts.join(" and ") || "it changed"} since it was assessed.`;
}

/** The scan's reading classes drawn small: each pixel block the thinnest band in it, excluded where none. */
function ThicknessMap({ scanId, fingerprint, rows, cols }: { scanId: string; fingerprint: string; rows: number; cols: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const stop = new AbortController();
    setFailed(false);
    fetchReadingClasses(scanId, null, stop.signal).then((classes) => draw(canvas.current, classes, rows, cols), () => !stop.signal.aborted && setFailed(true));
    return () => stop.abort();
  }, [scanId, fingerprint, rows, cols]);
  if (failed) return <p className="text-xs text-muted-foreground">The readings couldn't be read.</p>;
  return <canvas ref={canvas} width={298} height={160} className="block h-[160px] w-full rounded-[2px] border" role="img" aria-label="Thickness map: position along the scan across, round the pipe down" />;
}

function draw(el: HTMLCanvasElement | null, classes: Uint8Array, rows: number, cols: number) {
  const ctx = el?.getContext("2d");
  if (!el || !ctx) return;
  const style = getComputedStyle(el);
  const colour = (name: string) => style.getPropertyValue(name).trim() || "#ccc";
  const bands = Array.from({ length: 7 }, (_, i) => colour(`--band-${i}`));
  const excluded = colour("--excluded");
  const W = el.width;
  const H = el.height;
  const across = Math.min(W, rows);   // position along the scan, left to right
  const down = Math.min(H, cols);     // round the pipe, top to bottom
  const cw = W / across;
  const ch = H / down;
  ctx.fillStyle = excluded;
  ctx.fillRect(0, 0, W, H);
  for (let x = 0; x < across; x++) {
    const r0 = Math.floor((x * rows) / across);
    const r1 = Math.max(r0 + 1, Math.floor(((x + 1) * rows) / across));
    for (let y = 0; y < down; y++) {
      const c0 = Math.floor((y * cols) / down);
      const c1 = Math.max(c0 + 1, Math.floor(((y + 1) * cols) / down));
      let thinnest = 99;
      for (let r = r0; r < r1; r++) for (let c = c0; c < c1; c++) {
        const k = classes[r * cols + c]!;
        if (k >= 10 && k < thinnest) thinnest = k;
      }
      if (thinnest === 99) continue;
      ctx.fillStyle = bands[thinnest - 10]!;
      ctx.fillRect(Math.floor(x * cw), Math.floor(y * ch), Math.ceil(cw), Math.ceil(ch));
    }
  }
}
