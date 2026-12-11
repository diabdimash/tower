// A scan previewed beside the Scans or Batches list (on its own or in a batch): its lowest remaining
// life and which check gives it, each check's life as a bar, why its answer is stale or failed, and the
// window that governs its lowest answer drawn as the window screen draws it (WindowSketch). A scan
// never assessed, or whose window can't be rebuilt, shows its whole thickness map instead. Then its
// batch, preset, readings and when it was assessed. The pipe comes first, under its name. Readings, 3D
// and Open take it further; Export writes its results to Excel, as a batch's export does.
import { AlertTriangle, X } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";

import { fetchAssessmentResults, fetchReadingClasses, fetchReadingSummary, fetchWindow, startScanExport, type CheckName, type Schemas } from "@/api/client";
import { Button } from "@/components/ui/button";
import { PipeChip } from "@/components/PipeChip";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";
import { LABELS, type InputKey } from "@/screens/assessment/inputFields";
import { BatchExport } from "@/screens/batches/BatchExport";
import { scanExportName } from "@/screens/batches/exportName";
import { drawThinnest } from "@/screens/scan/thinnestMap";

import { BandKey, WindowSketch } from "./WindowSketch";
import { CHECK_NAME, LEVEL_BAR, LEVEL_TEXT } from "@/lib/checks";

type Row = Schemas["BatchRow"];

const count = new Intl.NumberFormat("en-GB");
const years = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const day = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });
export const CHECK_ORDER: CheckName[] = ["collapse", "burst", "cf_bottom", "cf_top"];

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
  const lowest = row.checks.find((c) => c.check === row.lowest_check);
  const why = whyNote(row);
  const inputs = row.inputs;

  return (
    <aside aria-label={`Preview of ${scan.name}`} className="sticky top-0 flex h-[calc(100vh-1.75rem)] w-[388px] shrink-0 flex-col gap-4 overflow-y-auto border-l bg-surface p-5">
      <header className="flex flex-col gap-2">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <span className="min-w-0 flex-1 truncate">
            {scan.batch_id ? (
              <>
                Scan in{" "}
                <button type="button" className="text-link hover:underline" title="Open the batch" onClick={() => go(`/batches/${scan.batch_id}`)}>
                  {batchName ?? "its batch"}
                </button>
              </>
            ) : (
              "Scan on its own"
            )}
          </span>
          <Button variant="ghost" size="icon" className="-my-1 -mr-1 size-7" title="Close the preview" onClick={onClose}>
            <X />
          </Button>
        </div>
        <h2 className="text-base leading-snug font-semibold break-all" title={scan.name}>
          {scan.name}
        </h2>
        {inputs ? (
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[13px] text-ink-2">
            <PipeChip pipeType={inputs.pipe_type} long />
            <span>{inputs.external_diameter_in} in OD</span>
            <span>{years.format(inputs.nominal_wall_in * 25.4)} mm wall</span>
          </div>
        ) : (
          <div className="text-[13px] text-muted-foreground">Pipe not set: no inputs yet</div>
        )}
      </header>

      <div>
        <div className="flex items-baseline gap-2">
          <span className={cn("font-mono text-3xl font-medium", LEVEL_TEXT[row.lowest_level ?? ""] ?? "text-muted-foreground")}>{life == null ? "–" : years.format(life)}</span>
          {life != null && <span className="text-muted-foreground">years</span>}
        </div>
        <div className="text-xs text-muted-foreground">
          {lowest ? `lowest remaining life · ${CHECK_NAME[lowest.check] ?? lowest.check}${lowest.by_sensitivity ? " with sensitivity" : ""}` : row.state === "no_inputs" ? "No inputs yet" : "Not assessed yet"}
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

      <dl className="grid grid-cols-[76px_1fr] gap-x-3 gap-y-2 text-[13px]">
        <dt className="text-muted-foreground">Preset</dt>
        <dd className="truncate">{row.preset ? `${row.preset.name}${row.changed_from_preset.length ? ` · ${row.changed_from_preset.length} changed` : ""}` : <span className="text-muted-foreground">none</span>}</dd>
        <dt className="text-muted-foreground">Readings</dt>
        <dd className="font-mono">
          {count.format(scan.n_rows)} × {scan.n_cols}
          {summary && ` · ${years.format(summary.valid_pct)}% valid`}
        </dd>
        <dt className="text-muted-foreground">Assessed</dt>
        <dd>{row.assessment ? `${day.format(new Date(row.assessment.created_at))} · engine ${row.assessment.engine_version}` : <span className="text-muted-foreground">not yet</span>}</dd>
      </dl>

      <PreviewActions
        primary={
          <Button size="sm" className="w-full" onClick={() => go(`/scans/${scan.id}/assessment`)}>
            {row.assessment ? "Open" : "Set inputs"}
          </Button>
        }
      >
        <Button variant="outline" size="sm" onClick={() => go(`/scans/${scan.id}`)}>
          Readings
        </Button>
        <Button variant="outline" size="sm" onClick={() => go(`/scans/${scan.id}/3d`)}>
          3D
        </Button>
        <BatchExport
          batch={scan}
          start={startScanExport}
          nameFor={scanExportName}
          title="Export the scan's results to Excel: the batch export's sheets, for this scan"
          inRow
        />
      </PreviewActions>
    </aside>
  );
}

type CheckLine = Schemas["CheckCell"];

/** Each check's remaining life as a bar, full at the amber limit; checks that didn't run say so. A CF
 * check run with the sensitivity study shows its sensitivity answer, marked S, its own in the tooltip. */
export function CheckBars({ checks, scale }: { checks: CheckLine[]; scale: number }) {
  return (
    <dl className="grid grid-cols-[96px_1fr_56px] items-center gap-x-3 gap-y-2 text-[13px]">
      {CHECK_ORDER.map((k) => {
        const c = checks.find((x) => x.check === k);
        const v = c?.ran ? (c.life_years ?? null) : null;
        const tip = c?.by_sensitivity && c.remaining_life_years != null ? `With the sensitivity study. Without it: ${years.format(c.remaining_life_years)} y` : undefined;
        return (
          <div key={k} className="contents" title={tip}>
            <dt className="flex items-center gap-1.5">
              {CHECK_NAME[k]}
              {c?.by_sensitivity && <span className="rounded-[2px] bg-muted px-1 font-mono text-[10px] leading-4 text-ink-2" aria-label="with the sensitivity study">S</span>}
            </dt>
            <Bar value={v} level={c?.life_level} scale={scale} />
            <dd className={cn("text-right font-mono tabular-nums", LEVEL_TEXT[c?.life_level ?? ""] ?? "text-muted-foreground")}>{v == null ? (c ? "not run" : "–") : `${years.format(v)} y`}</dd>
          </div>
        );
      })}
    </dl>
  );
}

function Bar({ value, level, scale }: { value: number | null; level?: string | null; scale: number }) {
  return (
    <div className="h-1.5 overflow-hidden rounded-[2px] bg-hover">
      {value != null && <i className={cn("block h-full", LEVEL_BAR[level ?? ""] ?? "bg-line-strong")} style={{ width: `${Math.max(Math.min(value / scale, 1) * 100, 1.5)}%` }} />}
    </div>
  );
}

/** The window where the scan's lowest answer comes from; the whole map when it can't be rebuilt. */
function GoverningWindow({ assessmentId, scan }: { assessmentId: string; scan: Row["scan"] }) {
  const loaded = useApi(async () => {
    const results = await fetchAssessmentResults(assessmentId);
    const governing = results.governing;   // the check that sets the answer, as the backend counts it
    if (governing?.window_num == null) throw new Error("no window");
    const view = await fetchWindow(assessmentId, governing.check as CheckName, governing.window_num);
    return { view, check: governing.check };
  }, [assessmentId]);
  const state = loaded.state === "ready" ? loaded.value : loaded.state;

  if (state === "failed") return <WholeMap scan={scan} />;
  return (
    <div>
      <div className="mb-1.5 flex items-baseline gap-2">
        <span className="text-xs font-medium text-ink-2">{state === "loading" ? "Window" : `Window ${state.view.window_num} of ${state.view.window_count}`}</span>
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
        <span className="text-xs font-medium text-ink-2">Thickness map</span>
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

/** A preview's buttons, kept to two rows whatever its width: its other actions sharing one row in
 * equal widths, the main one (Open) the full width under them. */
export function PreviewActions({ primary, children }: { primary: ReactNode; children: ReactNode }) {
  return (
    <div className="mt-auto flex flex-col gap-2 border-t pt-3">
      <div className="grid auto-cols-fr grid-flow-col gap-2">{children}</div>
      {primary}
    </div>
  );
}
