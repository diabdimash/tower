// An assessment's results: the headline answer per check, each check's
// remaining life along the scan, and the scan's assessments to choose from,
// each saying whether it is stale or by an older engine. A stale one says
// what has changed since it was made.
import { CircleAlert, CircleCheck, History, TriangleAlert } from "lucide-react";
import { lazy, Suspense, useEffect, useMemo, useState } from "react";

import { fetchAssessmentResults, type AssessmentResults, type AssessmentState, type CheckAnswer, type RemainingLifeLimits } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { CHECK_LABELS, chartRows, describeChanged, levelText, mm, olderEngine, shownValues, where, worst, years } from "./results";

const RemainingLifeChart = lazy(() => import("./RemainingLifeChart"));

const when = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
const oneDp = new Intl.NumberFormat("en-GB", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

type Props = {
  states: AssessmentState[] | null;   // newest first; null while loading
  chosen: string | null;              // the assessment asked for; null for the newest
  onChoose: (assessmentId: string | null) => void;
};

export function ResultsView({ states, chosen, onChoose }: Props) {
  const newest = states?.[0] ?? null;
  const shownId = chosen && states?.some((s) => s.assessment_id === chosen) ? chosen : (newest?.assessment_id ?? null);
  const [results, setResults] = useState<AssessmentResults | null>(null);
  const [failed, setFailed] = useState<string | null>(null);

  // Opened again whenever the scan's assessments change: a stale note follows the inputs as they are saved
  useEffect(() => {
    if (!shownId) return;
    let current = true;
    setFailed(null);
    fetchAssessmentResults(shownId).then(
      (r) => current && setResults(r),
      (e: unknown) => current && setFailed(e instanceof Error ? e.message : String(e)),
    );
    return () => {
      current = false;
    };
  }, [shownId, states]);

  if (states === null) return <p className="p-6 text-sm text-muted-foreground">Opening…</p>;
  if (!newest) {
    return (
      <div className="p-6 text-sm text-muted-foreground">
        This scan hasn't been assessed yet. Assess it, and its answer is shown here.
      </div>
    );
  }
  const showing = results && results.state.assessment_id === shownId ? results : null;
  return (
    <div className="min-h-0 flex-1 overflow-auto lg:grid lg:grid-cols-[minmax(0,1fr)_18rem] lg:grid-rows-[minmax(0,1fr)] lg:overflow-hidden">
      <div className="min-w-0 space-y-4 p-4 lg:overflow-auto">
        {failed ? (
          <p className="text-sm text-destructive">Couldn't open this assessment: {failed}</p>
        ) : !showing ? (
          <p className="text-sm text-muted-foreground">Opening the assessment…</p>
        ) : (
          <Answer results={showing} isNewest={showing.state.assessment_id === newest.assessment_id} newest={newest} onShowNewest={() => onChoose(null)} />
        )}
      </div>
      <aside className="border-t lg:overflow-auto lg:border-t-0 lg:border-l">
        <Assessments states={states} shownId={shownId} onChoose={(id) => onChoose(id === newest.assessment_id ? null : id)} />
      </aside>
    </div>
  );
}

function Answer({ results, isNewest, newest, onShowNewest }: { results: AssessmentResults; isNewest: boolean; newest: AssessmentState; onShowNewest: () => void }) {
  const { state, checks, limits, derived } = results;
  const rows = useMemo(() => chartRows(results), [results]);
  const lowest = worst(checks);
  const engine = olderEngine(state, results.engine_version_now);
  return (
    <>
      {!isNewest && (
        <div className="flex items-center gap-3 rounded-lg border bg-muted px-3 py-2 text-sm">
          <History className="size-4 shrink-0 text-muted-foreground" />
          <span>
            An earlier assessment, made {when.format(new Date(state.created_at))}. The newest was made {when.format(new Date(newest.created_at))}.
          </span>
          <Button size="sm" variant="outline" className="ml-auto" onClick={onShowNewest}>
            Show the newest
          </Button>
        </div>
      )}
      {(results.changed || engine) && (
        <div role="note" className="flex gap-3 rounded-lg border border-warning-foreground/25 bg-warning px-3 py-2 text-sm text-warning-foreground">
          <CircleAlert className="mt-0.5 size-4 shrink-0" />
          <div className="space-y-0.5">
            {results.changed && <p className="font-medium">This assessment is stale: it no longer describes the scan as it is now.</p>}
            {results.changed && describeChanged(results.changed).map((line) => <p key={line}>{line}</p>)}
            {engine && <p>{engine}</p>}
          </div>
        </div>
      )}

      <section aria-labelledby="headline">
        <div className="mb-2 flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 id="headline" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
            Headline answer
          </h2>
          {lowest && (
            <p className="text-sm">
              Lowest remaining life <b className="tabular-nums">{years(lowest.remaining_life_years)}</b>, {(CHECK_LABELS[lowest.check] ?? lowest.check).toLowerCase()}, at{" "}
              <span className="tabular-nums">{mm(lowest.position_mm)}</span>
            </p>
          )}
          <p className="ml-auto text-xs text-muted-foreground tabular-nums">
            {when.format(new Date(state.created_at))} · Readings v{state.readings_version ?? "?"} · engine {state.engine_version} ·{" "}
            {oneDp.format(results.seconds)} s
          </p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 2xl:grid-cols-4">
          {checks.map((c) => (
            <CheckCard key={c.check} answer={c} limits={limits} />
          ))}
        </div>
        <Windowing derived={derived} />
      </section>

      <section aria-labelledby="along" className="rounded-lg border bg-surface p-3">
        <h2 id="along" className="mb-1 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
          Remaining life along the scan, years
        </h2>
        <Suspense fallback={<p className="text-sm text-muted-foreground">Drawing…</p>}>
          <RemainingLifeChart rows={rows} limits={limits} />
        </Suspense>
      </section>
    </>
  );
}

const LEVEL_STYLE = {
  red: { ink: "text-rl-red", chip: "bg-rl-red-soft text-rl-red", Icon: CircleAlert },
  amber: { ink: "text-rl-amber", chip: "bg-rl-amber-soft text-rl-amber", Icon: TriangleAlert },
  ok: { ink: "text-rl-ok", chip: "bg-muted text-rl-ok", Icon: CircleCheck },
} as const;

function Level({ level, limits, small }: { level: CheckAnswer["level"]; limits: RemainingLifeLimits; small?: boolean }) {
  if (!level) return null;
  const { chip, Icon } = LEVEL_STYLE[level];
  return (
    <span className={cn("inline-flex shrink-0 items-center gap-1 rounded-md px-1.5 py-0.5 whitespace-nowrap", small ? "text-[11px]" : "text-xs", chip)}>
      <Icon className="size-3.5" />
      {levelText(level, limits)}
    </span>
  );
}

function CheckCard({ answer, limits }: { answer: CheckAnswer; limits: RemainingLifeLimits }) {
  const label = CHECK_LABELS[answer.check] ?? answer.check;
  if (!answer.ran) {
    return (
      <div className="rounded-lg border border-dashed px-3 py-2 text-muted-foreground">
        <h3 className="text-sm font-medium">{label}</h3>
        <p className="text-sm">Not run</p>
      </div>
    );
  }
  const has = answer.remaining_life_years !== null && answer.remaining_life_years !== undefined;
  const sens = answer.sensitivity;
  return (
    <div className="rounded-lg border bg-surface px-3 py-2">
      <div className="flex items-center gap-2">
        <h3 className="text-sm font-medium">{label}</h3>
        <span className="ml-auto">
          <Level level={answer.level} limits={limits} />
        </span>
      </div>
      <p className={cn("mt-1 text-2xl font-semibold tabular-nums", answer.level && LEVEL_STYLE[answer.level].ink)}>
        {has ? years(answer.remaining_life_years) : "–"}
      </p>
      <p className="text-xs text-muted-foreground tabular-nums">{where(answer)}</p>
      {has && (
        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 text-xs">
          {shownValues(answer).map(({ label, text }) => (
            <div key={label} className="contents">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="text-right tabular-nums">{text}</dd>
            </div>
          ))}
        </dl>
      )}
      {sens && (
        <div className="mt-2 border-t pt-1.5 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-muted-foreground">Sensitivity study</span>
            <span className="ml-auto">
              <Level level={sens.level} limits={limits} small />
            </span>
          </div>
          <p className="tabular-nums">
            <b className={cn(sens.level && LEVEL_STYLE[sens.level].ink)}>{years(sens.remaining_life_years)}</b>
            {sens.position_mm !== null && sens.position_mm !== undefined && <span className="text-muted-foreground"> at {mm(sens.position_mm)}</span>}
          </p>
        </div>
      )}
    </div>
  );
}

function Windowing({ derived }: { derived: AssessmentResults["derived"] }) {
  const n = (k: string) => (typeof derived[k] === "number" ? (derived[k] as number) : null);
  const count = n("window_count");
  const width = n("window_width");
  const step = n("window_step");
  const dp = n("differential_pressure_psi");
  const parts = [];
  if (count !== null) parts.push(`${count} window${count === 1 ? "" : "s"}${width !== null ? ` of ${width} readings` : ""}${step !== null ? `, every ${step}` : ""}`);
  if (dp !== null) parts.push(`differential pressure at the bottom ${oneDp.format(dp)} psi`);
  if (!parts.length) return null;
  return <p className="mt-2 text-xs text-muted-foreground tabular-nums">{parts.join(" · ")}</p>;
}

function Assessments({ states, shownId, onChoose }: { states: AssessmentState[]; shownId: string | null; onChoose: (id: string) => void }) {
  return (
    <div className="p-3">
      <h2 className="mb-2 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        Assessments of this scan · {states.length}
      </h2>
      <ol className="space-y-1">
        {states.map((s, i) => {
          const level = s.lowest_level;
          return (
            <li key={s.assessment_id}>
              <button
                type="button"
                aria-current={s.assessment_id === shownId}
                onClick={() => onChoose(s.assessment_id)}
                className={cn(
                  "w-full rounded-md px-2 py-1.5 text-left text-sm hover:bg-muted",
                  s.assessment_id === shownId && "bg-accent text-accent-foreground hover:bg-accent",
                )}
              >
                <div className="flex items-baseline gap-2">
                  <span className="truncate tabular-nums">{when.format(new Date(s.created_at))}</span>
                  <span className={cn("ml-auto shrink-0 font-medium tabular-nums", level && LEVEL_STYLE[level].ink)}>
                    {s.lowest_remaining_life_years === null || s.lowest_remaining_life_years === undefined ? "–" : `${oneDp.format(s.lowest_remaining_life_years)} y`}
                  </span>
                </div>
                <div className="mt-0.5 flex flex-wrap items-center gap-1 text-xs text-muted-foreground">
                  <span className="tabular-nums">Readings v{s.readings_version ?? "?"}</span>
                  {i === 0 && <Tag>Newest</Tag>}
                  {s.stale && <Tag tone="warning">Stale</Tag>}
                  {s.older_engine && <Tag tone="warning">Engine {s.engine_version}</Tag>}
                </div>
              </button>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function Tag({ children, tone }: { children: React.ReactNode; tone?: "warning" }) {
  return (
    <span className={cn("rounded px-1 py-px text-[11px]", tone === "warning" ? "bg-warning text-warning-foreground" : "bg-muted text-muted-foreground")}>
      {children}
    </span>
  );
}
