// A flaw's answers: the one chosen (the newest unless another is asked for),
// whether it still describes the flaw and why not, its headline, v1's answer
// beside it for a flaw imported from v1, and its four charts.
import { CircleAlert, CircleCheck, Loader2 } from "lucide-react";
import { lazy, Suspense, useEffect, useState } from "react";

import {
  ApiFailure, fetchGrowth, fetchHistogramBins, fetchV1Answer,
  type FatigueResults, type FlawV1Answer, type GrowthHistory, type HistogramBins,
} from "@/api/client";
import { cn } from "@/lib/utils";

import { changedText, compareWithV1 } from "./answers";
import { failureLabel } from "./listState";

const FatigueCharts = lazy(() => import("./FatigueCharts"));

const life = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const r3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : String(e));
const years = (v: number | null | undefined) => (v == null ? "–" : `${life.format(v)} years`);
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);

type Props = {
  flawId: string;
  answers: FatigueResults[] | null;   // newest first; null while loading
  chosen: string | null;
  onChoose: (assessmentId: string | null) => void;
  engineNow?: string;
};

export function ResultsPanel({ flawId, answers, chosen, onChoose, engineNow }: Props) {
  const [v1, setV1] = useState<FlawV1Answer | null>(null);
  useEffect(() => {
    let current = true;
    fetchV1Answer(flawId).then((a) => current && setV1(a ?? null), () => undefined);
    return () => {
      current = false;
    };
  }, [flawId]);

  if (answers === null) return <p className="p-6 text-muted-foreground">Loading…</p>;
  const shown = answers.find((a) => a.assessment.id === chosen) ?? answers[0];
  if (!shown) {
    return (
      <div className="flex flex-col gap-4 p-4">
        <p className="text-muted-foreground">This flaw hasn't been assessed in v2 yet. Assess it to see its answer and charts.</p>
        {v1 && <V1Card v1={v1} shown={null} />}
      </div>
    );
  }
  return <Answer key={shown.assessment.id} shown={shown} answers={answers} onChoose={onChoose} v1={v1} engineNow={engineNow} />;
}

function Answer({ shown, answers, onChoose, v1, engineNow }: { shown: FatigueResults; answers: FatigueResults[]; onChoose: (id: string | null) => void; v1: FlawV1Answer | null; engineNow?: string }) {
  const a = shown.assessment;
  const r = a.results as Record<string, unknown>;
  const [growth, setGrowth] = useState<GrowthHistory | "loading" | string>("loading");
  const [bins, setBins] = useState<HistogramBins | null>(null);

  useEffect(() => {
    let current = true;
    fetchGrowth(a.id).then((g) => current && setGrowth(g), (e: unknown) => current && setGrowth(why(e)));
    fetchHistogramBins(a.histogram.fingerprint).then((b) => current && setBins(b), () => undefined);
    return () => {
      current = false;
    };
  }, [a.id, a.histogram.fingerprint]);

  const newest = answers[0]?.assessment.id === a.id;
  const stale = changedText(shown.changed, a.engine_version, engineNow);
  return (
    <div className="flex flex-col gap-4 p-4">
      <div className="flex flex-wrap items-center gap-3 text-sm">
        {answers.length > 1 ? (
          <select
            aria-label="Assessment shown"
            value={a.id}
            onChange={(e) => onChoose(e.target.value === answers[0]?.assessment.id ? null : e.target.value)}
            className="h-8 rounded-md border bg-surface px-2"
          >
            {answers.map((x, i) => (
              <option key={x.assessment.id} value={x.assessment.id}>
                {i === 0 ? "Newest · " : ""}
                {when.format(new Date(x.assessment.created_at))} · {years(x.answer.remaining_life_years)}
              </option>
            ))}
          </select>
        ) : (
          <span className="text-muted-foreground">Assessed {when.format(new Date(a.created_at))}</span>
        )}
        {shown.up_to_date ? (
          <span className="flex items-center gap-1.5 text-muted-foreground">
            <CircleCheck className="size-4 text-emerald-600" />
            Up to date: made with the flaw's inputs and histogram as they are now
          </span>
        ) : (
          <span className="flex items-center gap-1.5 rounded bg-warning px-2 py-0.5 text-warning-foreground" title={stale}>
            <CircleAlert className="size-4 shrink-0" />
            <span className="truncate">{newest ? "Stale" : "An older answer"}: {stale}</span>
          </span>
        )}
        {a.origin && <span className="text-muted-foreground">Received from {a.origin.machine ?? "another machine"}</span>}
      </div>

      <div className="grid gap-3 [grid-template-columns:repeat(auto-fill,minmax(12rem,1fr))]">
        <Figure label="Remaining life" value={years(shown.answer.remaining_life_years)} strong />
        <Figure label="Failure mode" value={failureLabel(shown.answer.failure_mode)} />
        <Figure
          label="Final crack"
          value={`a ${num(r.final_a_mm) === null ? "–" : mm.format(num(r.final_a_mm)!)} × 2c ${num(r.final_2c_mm) === null ? "–" : mm.format(num(r.final_2c_mm)!)} mm`}
          note={num(r.a_over_B) !== null ? `a/B ${r3.format(num(r.a_over_B)!)}` : undefined}
        />
        <Figure
          label="Assessed against"
          value={`${depthFormat.format(a.histogram.water_depth_ft)} ft · zone ${a.histogram.zone}`}
          note={`${a.histogram.source_name || a.histogram.source} · engine ${a.engine_version} · ${life.format(a.seconds)} s`}
        />
      </div>

      {v1 && <V1Card v1={v1} shown={shown} />}

      {growth === "loading" && (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Rebuilding the crack's growth for the charts…
        </p>
      )}
      {typeof growth === "string" && growth !== "loading" && <p className="text-sm text-destructive">The charts can't be drawn: {growth}</p>}
      {typeof growth === "object" && (
        <Suspense fallback={<p className="text-sm text-muted-foreground">Loading the charts…</p>}>
          <FatigueCharts
            growth={growth}
            bins={bins}
            wallMm={a.inputs.wall_thickness_mm}
            finalLr={num(r.final_Lr)}
            finalKr={num(r.final_Kr)}
            thresholdDeltaK={a.inputs.paris_delta_K_th ?? null}
          />
        </Suspense>
      )}
    </div>
  );
}

function Figure({ label, value, note, strong }: { label: string; value: string; note?: string; strong?: boolean }) {
  return (
    <div className="min-w-0 rounded-lg border bg-surface px-3 py-2">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className={cn("truncate tabular-nums", strong ? "text-xl font-semibold" : "font-medium")} title={value}>
        {value}
      </p>
      {note && (
        <p className="truncate text-xs text-muted-foreground" title={note}>
          {note}
        </p>
      )}
    </div>
  );
}

/** What v1 showed for this imported flaw, beside v2's answer, and whether they were made alike. */
function V1Card({ v1, shown }: { v1: FlawV1Answer; shown: FatigueResults | null }) {
  const compared = shown ? compareWithV1(v1, shown.assessment, shown.answer.remaining_life_years) : null;
  const alike = compared && compared.inputsDiffer !== null && compared.inputsDiffer.length === 0 && !compared.histogramDiffers;
  return (
    <section className="rounded-lg border border-dashed px-3 py-2 text-sm">
      <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        What v1 showed{v1.made_at ? ` · ${when.format(new Date(v1.made_at))}` : ""}
      </h3>
      <div className="flex flex-wrap gap-x-6 gap-y-1">
        <span>
          Remaining life <b className="tabular-nums">{years(v1.remaining_life_years)}</b>
        </span>
        <span>
          Failure mode <b>{failureLabel(v1.failure_mode)}</b>
        </span>
        {v1.final_a_mm != null && v1.final_2c_mm != null && (
          <span className="tabular-nums">
            Final crack <b>a {mm.format(v1.final_a_mm)} × 2c {mm.format(v1.final_2c_mm)} mm</b>
          </span>
        )}
        {compared?.lifeDifference != null && (
          <span className="tabular-nums text-muted-foreground">
            {Math.abs(compared.lifeDifference) < 0.05 ? "v2 gives the same, to 0.1 year" : `v2 ${compared.lifeDifference > 0 ? "+" : "−"}${life.format(Math.abs(compared.lifeDifference))} years`}
          </span>
        )}
      </div>
      {compared && (
        <p className="mt-1 text-xs text-muted-foreground">
          {alike
            ? "v1 ran the same inputs and histogram as this answer."
            : [
                compared.inputsDiffer === null
                  ? "v2 couldn't read the inputs v1 ran"
                  : compared.inputsDiffer.length
                    ? `v1 ran other values for: ${compared.inputsDiffer.join(", ")}`
                    : null,
                compared.histogramDiffers,
              ]
                .filter(Boolean)
                .join(". ") + "."}
        </p>
      )}
    </section>
  );
}
