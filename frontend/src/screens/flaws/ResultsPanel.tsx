// A flaw's answers: the one chosen (the newest unless another is asked for),
// whether it still describes the flaw and why not, its headline, v1's answer
// beside it for a flaw imported from v1, and its four charts.
import { CircleAlert, Loader2 } from "lucide-react";
import { lazy, Suspense, useMemo } from "react";

import {
  fetchGrowth, fetchV1Answer,
  type FatigueResults, type FlawV1Answer, type GrowthHistory,
} from "@/api/client";
import { cn } from "@/lib/utils";

import { changedText, compareWithV1 } from "./answers";
import { LEVEL_STYLE } from "../assessment/RemainingLife";
import { Card } from "./ChartCard";
import { GrowingFlaw } from "./GrowingFlaw";
import { growthOf, useGrowthPlayer } from "./growthPlayer";
import { failureLabel } from "./flawText";
import { errorText } from "@/lib/errors";
import { useApi } from "@/lib/use-api";

const FatigueCharts = lazy(() => import("./FatigueCharts"));

const life = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const mm = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 2 });
const r3 = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const depthFormat = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1 });
const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const years = (v: number | null | undefined) => (v == null ? "–" : `${life.format(v)} years`);
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);

type Props = {
  flawId: string;
  answers: FatigueResults[] | null;   // newest first; null while loading
  chosen: string | null;
  onChoose: (assessmentId: string | null) => void;
  engineNow?: string;
  notReady?: string | null;   // why it can't be assessed yet, said where its answer would be
};

export function ResultsPanel({ flawId, answers, chosen, onChoose, engineNow, notReady }: Props) {
  const v1Answer = useApi(() => fetchV1Answer(flawId), [flawId]);
  const v1 = v1Answer.state === "ready" ? (v1Answer.value ?? null) : null;

  if (answers === null) return <p className="p-5 text-muted-foreground">Loading…</p>;
  const shown = answers.find((a) => a.assessment.id === chosen) ?? answers[0];
  if (!shown) {
    return (
      <div className="flex flex-col gap-4 p-5">
        <p className="text-muted-foreground">{notReady ? `Not ready to assess. ${notReady}.` : "Not assessed in v2 yet. Assess it to see its answer and charts."}</p>
        {v1 && <V1Card v1={v1} shown={null} />}
      </div>
    );
  }
  return <Answer key={shown.assessment.id} shown={shown} answers={answers} onChoose={onChoose} v1={v1} engineNow={engineNow} />;
}

function Answer({ shown, answers, onChoose, v1, engineNow }: { shown: FatigueResults; answers: FatigueResults[]; onChoose: (id: string | null) => void; v1: FlawV1Answer | null; engineNow?: string }) {
  const a = shown.assessment;
  const r = a.results;
  const loaded = useApi(() => fetchGrowth(a.id), [a.id]);
  const growth: GrowthHistory | "loading" | string = loaded.state === "ready" ? loaded.value : loaded.state === "failed" ? errorText(loaded.error) : "loading";

  const newest = answers[0]?.assessment.id === a.id;
  const stale = changedText(shown.changed, a.engine_version, engineNow);
  const lr = num(r.final_Lr);
  const kr = num(r.final_Kr);
  const finalA = num(r.final_a_mm);
  const final2c = num(r.final_2c_mm);
  const ins = a.inputs;
  const played = useMemo(() => (typeof growth === "object" ? growthOf(growth) : null), [growth]);
  const [player, toggle, seek] = useGrowthPlayer(played != null);
  const level = shown.answer.level ?? null;
  const compared = v1 ? compareWithV1(v1, a, shown.answer.remaining_life_years) : null;

  const crackCard = (
    <Card title="The crack in the wall" note={played ? "as it grows, year by year" : "as assessed"}>
      <GrowingFlaw
        large
        shape={{ a: ins.initial_a_mm, twoC: ins.initial_2c_mm, p: ins.embedment_p_mm, wall: ins.wall_thickness_mm, location: ins.crack_location }}
        growth={played}
        player={player}
        onToggle={toggle}
        onSeek={seek}
        end={(gone) => (gone ? <b className="font-medium text-rl-red">{failureLabel(shown.answer.failure_mode)}</b> : null)}
      />
    </Card>
  );

  return (
    <div className="flex flex-col gap-3 p-4">
      {!shown.up_to_date && (
        <p className="flex min-w-0 items-center gap-2 rounded-md bg-warning px-3 py-2 text-[13px] text-warning-foreground" title={stale}>
          <CircleAlert className="size-4 shrink-0" />
          <span className="truncate">
            {newest ? "This answer" : "An older answer"} is from {when.format(new Date(a.created_at))}. {stale}.
          </span>
        </p>
      )}

      <section className="overflow-hidden rounded-md border bg-surface">
        <div className="flex items-stretch border-b bg-muted">
          <Figure
            name="Remaining life"
            value={shown.answer.remaining_life_years == null ? "–" : `${life.format(shown.answer.remaining_life_years)} y`}
            note={failureLabel(shown.answer.failure_mode)}
            ink={level ? LEVEL_STYLE[level as keyof typeof LEVEL_STYLE]?.ink : undefined}
            faded={!shown.up_to_date}
          />
          <Figure name="Final crack" value={finalA === null || final2c === null ? "–" : `${mm.format(finalA)} × ${mm.format(final2c)}`} note="a × 2c, mm" />
          <Figure name="At failure" value={lr === null || kr === null ? "–" : `${r3.format(lr)} · ${r3.format(kr)}`} note="Lr · Kr" />
          {v1 && (
            <Figure
              name="v1 showed"
              value={v1.remaining_life_years == null ? "–" : `${life.format(v1.remaining_life_years)} y`}
              note={compared?.lifeDifference == null ? undefined : Math.abs(compared.lifeDifference) < 0.05 ? "the same" : `v2 ${compared.lifeDifference > 0 ? "+" : "−"}${life.format(Math.abs(compared.lifeDifference))} y`}
            />
          )}
          {answers.length > 1 && (
            <div className="flex shrink-0 items-center px-3">
              <select
                aria-label="Assessment shown"
                title="The assessment shown"
                value={a.id}
                onChange={(e) => onChoose(e.target.value === answers[0]?.assessment.id ? null : e.target.value)}
                className="h-7 max-w-44 rounded-[4px] border bg-surface px-2 text-xs"
              >
                {answers.map((x, i) => (
                  <option key={x.assessment.id} value={x.assessment.id}>
                    {i === 0 ? "Newest · " : ""}
                    {when.format(new Date(x.assessment.created_at))} · {years(x.answer.remaining_life_years)}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
        <p className="flex flex-wrap gap-x-4 px-4 py-1.5 text-xs text-muted-foreground">
          <span>
            Histogram <span className="text-ink-2">{depthFormat.format(a.histogram.water_depth_ft)} ft · zone {a.histogram.zone} · {a.histogram.source_name || a.histogram.source}</span>
          </span>
          <span>
            Assessed <span className="text-ink-2">{when.format(new Date(a.created_at))}</span>
          </span>
          <span>
            Engine <span className="font-mono text-ink-2">{a.engine_version}</span> · {life.format(a.seconds)} s
          </span>
          {a.origin && <span>Received from {a.origin.machine ?? "another machine"}</span>}
        </p>
      </section>

      {v1 && compared && <V1Card v1={v1} shown={shown} />}

      {growth === "loading" && (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Rebuilding the crack's growth for the charts…
        </p>
      )}
      {typeof growth === "string" && growth !== "loading" && (
        <>
          <p className="text-sm text-destructive">The charts can't be drawn: {growth}</p>
          {crackCard}
        </>
      )}
      {typeof growth === "object" && (
        <Suspense fallback={<p className="text-sm text-muted-foreground">Loading the charts…</p>}>
          <FatigueCharts
            growth={growth}
            wallMm={ins.wall_thickness_mm}
            finalLr={lr}
            finalKr={kr}
            thresholdDeltaK={ins.paris_delta_K_th ?? null}
            lead={crackCard}
          />
        </Suspense>
      )}
    </div>
  );
}

/** One figure of the answer, in the strip across its top (as the corrosion results' tabs). */
function Figure({ name, value, note, ink, faded }: { name: string; value: string; note?: string; ink?: string; faded?: boolean }) {
  return (
    <div className={cn("flex min-w-0 flex-1 basis-0 flex-col gap-0.5 border-r px-4 py-2", faded && "opacity-80")}>
      <span className="truncate text-[13px] font-medium text-ink-2">{name}</span>
      <span className="flex min-w-0 items-baseline gap-1.5">
        <span className={cn("shrink-0 font-mono text-[15px] tabular-nums", ink ?? "text-foreground")}>{value}</span>
        {note && <span className="truncate text-[11px] text-muted-foreground" title={note}>{note}</span>}
      </span>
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
