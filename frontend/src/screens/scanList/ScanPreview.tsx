// A scan previewed beside the Scans or Batches list (on its own or in a batch): its lowest remaining
// life and which check gives it, each check's life as a bar, why its answer is stale or failed, and the
// window that governs its lowest answer drawn as the window screen draws it (WindowSketch). A scan
// never assessed, or whose window can't be rebuilt, shows its whole thickness map instead. Then its
// batch, pipe, preset, readings and when it was assessed. Readings, 3D and Open take it further.
import { AlertTriangle, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { fetchAssessmentResults, fetchReadingClasses, fetchReadingSummary, fetchWindow, type CheckName, type Schemas, type WindowView } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { LABELS, type InputKey } from "@/screens/assessment/inputFields";
import { drawThinnest } from "@/screens/scan/thinnestMap";

import { BandKey, WindowSketch } from "./WindowSketch";

type Row = Schemas["BatchRow"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const day = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });
export const CHECK_NAME: Record<string, string> = { collapse: "Collapse", burst: "Burst", cf_bottom: "CF bottom", cf_top: "CF top" };
export const CHECK_ORDER: CheckName[] = ["collapse", "burst", "cf_bottom", "cf_top"];
export const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };
export const LEVEL_BAR: Record<string, string> = { red: "bg-rl-red", amber: "bg-rl-amber", ok: "bg-rl-ok" };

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
  const inputs = row.inputs;

  return (
    <aside aria-label={`Preview of ${scan.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-4 overflow-y-auto border-l bg-surface p-4">
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="t-label">{scan.batch_id ? "Scan in a batch" : "Scan"}</div>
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
        <div className="text-xs text-muted-foreground">
          {lowestCheck ? `lowest remaining life · ${CHECK_NAME[lowestCheck.check] ?? lowestCheck.check}` : row.state === "no_inputs" ? "No inputs yet" : "Not assessed yet"}
        </div>
      </div>

      {row.checks.some((c) => c.ran) && <CheckBars checks={row.checks} scale={limits.amber_below} />}

      {why && (
        <div className="flex items-start gap-2 rounded-[4px] bg-warning px-3 py-2 text-xs text-warning-foreground">
          <AlertTriangle className="mt-0.5 size-3.5 shrink-0" />
          <span>{why}</span>
        </div>
      )}

      {row.assessment ? (
        <GoverningWindow key={row.assessment.assessment_id} assessmentId={row.assessment.assessment_id} scan={scan} />
      ) : (
        <WholeMap scan={scan} />
      )}

      <dl className="grid grid-cols-[84px_1fr] gap-x-3 gap-y-2 text-[13px]">
        <dt className="t-label pt-0.5">Batch</dt>
        <dd className="truncate">
          {scan.batch_id ? (
            <button type="button" className="text-link hover:underline" onClick={() => go(`/batches/${scan.batch_id}`)}>
              {batchName ?? "its batch"}
            </button>
          ) : (
            <span className="text-muted-foreground">none · on its own</span>
          )}
        </dd>
        <dt className="t-label pt-0.5">Pipe</dt>
        <dd className="truncate">{inputs ? `${inputs.pipe_type} · ${inputs.external_diameter_in} in OD` : <span className="text-muted-foreground">no inputs yet</span>}</dd>
        <dt className="t-label pt-0.5">Preset</dt>
        <dd className="truncate">{row.preset ? `${row.preset.name}${row.changed_from_preset.length ? ` · ${row.changed_from_preset.length} changed` : ""}` : <span className="text-muted-foreground">none</span>}</dd>
        <dt className="t-label pt-0.5">Readings</dt>
        <dd className="font-mono">
          {count.format(scan.n_rows)} × {scan.n_cols}
          {summary && ` · ${years.format(summary.valid_pct)}% valid`}
        </dd>
        <dt className="t-label pt-0.5">Nominal</dt>
        <dd className="font-mono">{inputs ? `${years.format(inputs.nominal_wall_in * 25.4)} mm (${inputs.nominal_wall_in} in)` : "–"}</dd>
        <dt className="t-label pt-0.5">Assessed</dt>
        <dd>{row.assessment ? `${day.format(new Date(row.assessment.created_at))} · engine ${row.assessment.engine_version}` : <span className="text-muted-foreground">not yet</span>}</dd>
      </dl>

      <div className="mt-auto flex gap-2">
        <Button variant="outline" size="sm" onClick={() => go(`/scans/${scan.id}`)}>
          Readings
        </Button>
        <Button variant="outline" size="sm" onClick={() => go(`/scans/${scan.id}/3d`)}>
          3D
        </Button>
        <Button size="sm" className="ml-auto" onClick={() => go(`/scans/${scan.id}/assessment`)}>
          {row.assessment ? "Open" : "Set inputs"}
        </Button>
      </div>
    </aside>
  );
}

/** Each check's remaining life as a bar, full at the amber limit; checks that didn't run say so. */
export function CheckBars({ checks, scale }: { checks: { check: string; ran: boolean; remaining_life_years?: number | null; level?: string | null }[]; scale: number }) {
  return (
    <dl className="grid grid-cols-[76px_1fr_56px] items-center gap-x-3 gap-y-2 text-[13px]">
      {CHECK_ORDER.map((k) => {
        const c = checks.find((x) => x.check === k);
        const v = c?.ran ? (c.remaining_life_years ?? null) : null;
        return (
          <div key={k} className="contents">
            <dt>{CHECK_NAME[k]}</dt>
            <div className="h-1.5 overflow-hidden rounded-[2px] bg-hover">
              {v != null && <i className={cn("block h-full", LEVEL_BAR[c?.level ?? ""] ?? "bg-line-strong")} style={{ width: `${Math.max(Math.min(v / scale, 1) * 100, 1.5)}%` }} />}
            </div>
            <dd className={cn("text-right font-mono tabular-nums", LEVEL_TEXT[c?.level ?? ""] ?? "text-muted-foreground")}>{v == null ? (c ? "not run" : "–") : `${years.format(v)} y`}</dd>
          </div>
        );
      })}
    </dl>
  );
}

/** The window where the scan's lowest answer comes from; the whole map when it can't be rebuilt. */
function GoverningWindow({ assessmentId, scan }: { assessmentId: string; scan: Row["scan"] }) {
  const [state, setState] = useState<{ view: WindowView; check: string } | "loading" | "failed">("loading");
  useEffect(() => {
    let stop = false;
    (async () => {
      const results = await fetchAssessmentResults(assessmentId);
      const lowest = results.checks.filter((c) => c.ran && c.remaining_life_years != null && c.window_num != null).sort((a, b) => a.remaining_life_years! - b.remaining_life_years!)[0];
      if (!lowest) throw new Error("no window");
      const view = await fetchWindow(assessmentId, lowest.check as CheckName, lowest.window_num!);
      if (!stop) setState({ view, check: lowest.check });
    })().catch(() => !stop && setState("failed"));
    return () => {
      stop = true;
    };
  }, [assessmentId]);

  if (state === "failed") return <WholeMap scan={scan} />;
  return (
    <div>
      <div className="mb-1.5 flex items-baseline gap-2">
        <span className="t-label">{state === "loading" ? "Window" : `Window ${state.view.window_num} of ${state.view.window_count}`}</span>
        <span className="flex-1" />
        {state !== "loading" && <span className="text-xs text-muted-foreground">{CHECK_NAME[state.check] ?? state.check} governs here</span>}
      </div>
      {state === "loading" ? <div className="h-[220px] animate-pulse rounded-[2px] bg-hover" /> : <WindowSketch view={state.view} />}
      <BandKey />
    </div>
  );
}

function WholeMap({ scan }: { scan: Row["scan"] }) {
  return (
    <div>
      <div className="mb-1.5 flex items-baseline">
        <span className="t-label">Thickness map</span>
        <span className="flex-1" />
        <span className="text-[11px] text-muted-foreground">whole scan · thinnest in each block</span>
      </div>
      <ThicknessMap scanId={scan.id} fingerprint={scan.fingerprint} rows={scan.n_rows} cols={scan.n_cols} />
      <BandKey />
    </div>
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
    fetchReadingClasses(scanId, null, stop.signal).then((classes) => drawThinnest(canvas.current, classes, rows, cols), () => !stop.signal.aborted && setFailed(true));
    return () => stop.abort();
  }, [scanId, fingerprint, rows, cols]);
  if (failed) return <p className="text-xs text-muted-foreground">The readings couldn't be read.</p>;
  return <canvas ref={canvas} width={356} height={160} className="block h-[160px] w-full rounded-[2px] border" role="img" aria-label="Thickness map: position along the scan across, round the pipe down" />;
}
