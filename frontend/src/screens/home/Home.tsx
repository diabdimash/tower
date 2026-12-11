// Home (Home design D, 2026-12): the analyses, one card each, grouped by the damage they assess. A
// card that works in this version shows its latest work as an engineering drawing (Local metal loss:
// the wall through the window that governs the latest assessed scan, a probe walking it; Fatigue
// crack growth: the latest assessed flaw in its wall, as it starts and as it fails, or an example
// until there is one), what it does, and ways to start. A planned one shows what it will assess as a
// drawing and says it is not in this version. Then v1's work to bring in, when there is some, and the
// recent jobs.
import { ChartSpline, CircleDot, Atom, Play, Ruler, ScanLine, Spline, type LucideIcon } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { useLocation } from "wouter";

import { api, data, fetchAssessmentResults, fetchGrowth, fetchWindow, importScan, type CheckName, type Schemas, type WindowView } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";
import { NewBatch } from "@/screens/batches/BatchList";
import { ImportJointList } from "@/screens/flawBatches/ImportJointList";
import { failureLabel, LOCATION_LABEL } from "@/screens/flaws/listState";
import { NewFlaw } from "@/screens/flaws/NewFlaw";
import { ACCEPT, Uploads, useImports } from "@/screens/imports";
import { lastActivity, when as ago } from "@/screens/scanList/lists";
import { CHECK_NAME, LEVEL_TEXT } from "@/screens/scanList/ScanPreview";
import { V1Offer } from "@/screens/v1import/V1Offer";

import { DRAWING_CSS, PLANNED_CAPTIONS, PLANNED_DRAWINGS } from "./drawings";
import { FlawDrawing, type FlawShape } from "./FlawDrawing";
import { probeMetres, useProbe, WallProfile } from "./WallProfile";

type Job = Schemas["JobActivity"];
type ScanRow = Schemas["BatchRow"];
type FlawRow = Schemas["FlawRow"];

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const ratio = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const mm = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

type Planned = { key: string; title: string; what: string; std: string; icon: LucideIcon; text: string };
const PLANNED: Record<string, Planned> = {
  gml: { key: "General metal loss", title: "General metal loss", what: "Uniform thinning", std: "API 579 Part 4", icon: Ruler, text: "Average thickness against the minimum required, for wall loss spread over a large area." },
  pitting: { key: "Pitting", title: "Pitting corrosion", what: "Pit couples", std: "API 579 Part 6", icon: CircleDot, text: "Widespread, localised or clustered pits, judged by pit couples, depth and spacing." },
  fad: { key: "Fracture assessment", title: "Crack-like flaws", what: "Fracture", std: "API 579 Part 9", icon: ChartSpline, text: "Failure assessment diagram for a crack-like flaw at one point in time, without growth." },
  hydrogen: { key: "Hydrogen damage", title: "Hydrogen blisters and HIC", what: "Hydrogen damage", std: "API 579 Part 7", icon: Atom, text: "Hydrogen blisters and hydrogen-induced cracking in carbon steel, from UT mapping." },
};

export function Home() {
  const [, navigate] = useLocation();
  const go = (to: string) => void leaveTo(navigate, to);
  const home = useApi(() => data(api.GET("/api/home")));
  const scans = useApi(() => data(api.GET("/api/scans/overview")));
  const flaws = useApi(() => data(api.GET("/api/flaws/overview")));
  const jobs = useJobs();
  const flawBatches = useApi(() => data(api.GET("/api/flaw-batches")));
  const [dialog, setDialog] = useState<"flaw" | "joints" | "batch" | null>(null);
  const imports = useImports(importScan, () => {
    home.reload();
    scans.reload();
  });

  const corrosion = home.state === "ready" ? home.value.corrosion : null;
  const fatigue = home.state === "ready" ? home.value.fatigue : null;
  const latestScan = scans.state === "ready" ? latestAssessed(scans.value.groups.flatMap((g) => g.rows)) : undefined;
  const latestFlaw = flaws.state === "ready" ? latestFlawOf(flaws.value.groups.flatMap((g) => g.rows)) : undefined;
  const importFiles = () => pickFile(ACCEPT, (f) => void imports.importFiles([f]), true, (all) => void imports.importFiles(all));

  return (
    <div className="flex min-h-full flex-col">
      <style>{DRAWING_CSS + HOME_CSS}</style>
      <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <b className="font-semibold">Home</b>
      </header>

      <div className="mx-auto flex w-full max-w-[1200px] flex-col gap-5 p-6">
        <div className="flex items-baseline gap-3">
          <h1 className="text-xl font-semibold">Analyses</h1>
          <span className="text-muted-foreground">Open one to see its scans, batches and results.</span>
        </div>
        {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
        <V1Offer
          onImported={() => {
            home.reload();
            scans.reload();
          }}
        />

        <Group title="Metal loss">
          <Card
            icon={ScanLine}
            tone="corrosion"
            title="Local metal loss"
            what="Corrosion"
            std="API 579 Part 5"
            onOpen={() => go("/scans")}
            text="Remaining life of a pipe wall from ultrasonic thickness grids: collapse, burst, CF bottom and CF top."
            facts={corrosion && `${count.format(corrosion.summary.scans)} ${corrosion.summary.scans === 1 ? "scan" : "scans"} in ${count.format(corrosion.groups.filter((g) => g.id).length)} batches${corrosion.summary.needs_assessing ? ` · ${count.format(corrosion.summary.needs_assessing)} need assessing` : ""}`}
            actions={[
              ["Import scans", importFiles],
              ["New batch", () => setDialog("batch")],
              ["Open package…", () => pickFile(".corr", (f) => openPackage({ file: f }))],
            ]}
          >
            {scans.state === "ready" && (latestScan ? <LatestScan row={latestScan} go={go} /> : <NothingYet text="No assessed scan yet. Import scans and assess one: its wall shows here." />)}
            {scans.state === "loading" && <div className="h-[230px] animate-pulse rounded-[4px] bg-hover" />}
          </Card>
          <PlannedCard p={PLANNED.gml!} />
          <PlannedCard p={PLANNED.pitting!} />
        </Group>

        <Group title="Cracks and material damage">
          <Card
            icon={Spline}
            tone="fatigue"
            title="Fatigue crack growth"
            what="Weld flaws"
            std="BS 7910"
            onOpen={() => go("/flaws")}
            text="Fatigue crack growth of weld flaws under a stress histogram, with a fracture check each cycle."
            facts={fatigue && `${count.format(fatigue.summary.flaws)} ${fatigue.summary.flaws === 1 ? "flaw" : "flaws"} in ${count.format(fatigue.groups.filter((g) => g.id).length)} flaw batches${fatigue.summary.needs_assessing ? ` · ${count.format(fatigue.summary.needs_assessing)} need assessing` : ""}`}
            actions={[
              ["New flaw", () => setDialog("flaw")],
              ["Import joint list", () => setDialog("joints")],
              ["Open package…", () => pickFile(".flaw", (f) => openPackage({ file: f }))],
            ]}
          >
            {flaws.state === "ready" && <LatestFlaw row={latestFlaw ?? null} go={go} />}
            {flaws.state === "loading" && <div className="h-[230px] animate-pulse rounded-[4px] bg-hover" />}
          </Card>
          <PlannedCard p={PLANNED.fad!} />
          <PlannedCard p={PLANNED.hydrogen!} />
        </Group>

        <Recent jobs={jobs} go={go} />
      </div>

      {dialog === "flaw" && (
        <NewFlaw
          batches={flawBatches.state === "ready" ? flawBatches.value : []}
          batchId={null}
          count={fatigue?.summary.flaws ?? 0}
          onClose={() => setDialog(null)}
          onMade={(id) => go(`/flaws/${id}`)}
        />
      )}
      {dialog === "joints" && <ImportJointList onClose={() => setDialog(null)} onImported={(b) => go(`/flaw-batches/${b.id}`)} />}
      {dialog === "batch" && <NewBatch onClose={() => setDialog(null)} onMade={(b) => go(`/batches/${b.id}`)} />}
    </div>
  );
}

const HOME_CSS = `
.flaw .lbl{stroke:var(--surface)}
.plan .flaw .lbl{stroke:var(--muted)}
.dv{display:grid;grid-template-columns:auto auto;gap:4px 12px;margin:0;font:400 11px/14px var(--font-mono)}
.dv dt{font:italic 400 11px/14px var(--font-sans);color:var(--muted-foreground)}
.dv dd{margin:0;text-align:right;color:var(--foreground)}
.dv dt sub{font-size:8px;line-height:0}

.dvu{font:400 10px/14px var(--font-mono);color:var(--muted-foreground);text-align:right;margin-top:4px}
`;

/** The scan most recently made or assessed among those with an answer. */
function latestAssessed(rows: ScanRow[]): ScanRow | null {
  const assessed = rows.filter((r) => r.assessment && r.lowest_remaining_life_years != null);
  return assessed.reduce<ScanRow | null>((best, r) => (!best || lastActivity(r) > lastActivity(best) ? r : best), null);
}

/** The flaw most recently assessed, else the most recently made one with a crack to draw. */
function latestFlawOf(rows: FlawRow[]): FlawRow | null {
  const drawable = rows.filter((r) => r.initial_a_mm != null && r.initial_2c_mm != null && r.wall_thickness_mm != null);
  const key = (r: FlawRow) => r.answer?.created_at ?? r.created_at;
  return drawable.reduce<FlawRow | null>((best, r) => (!best || key(r) > key(best) ? r : best), null);
}

function Group({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-3">
      <h2 className="t-label">{title}</h2>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(340px,1fr))] items-stretch gap-4">{children}</div>
    </section>
  );
}

function Card(props: {
  icon: LucideIcon;
  tone: "corrosion" | "fatigue";
  title: string;
  what: string;
  std: string;
  onOpen: () => void;
  text: string;
  facts: string | null | false;
  actions: [string, () => void][];
  children: ReactNode;
}) {
  const { icon: Icon, tone, title, what, std, onOpen, text, facts, actions, children } = props;
  return (
    <article className="flex flex-col overflow-hidden rounded-md border bg-surface">
      <div className="flex items-start gap-3 p-4 pb-3">
        <span className={cn("grid size-7 shrink-0 place-items-center rounded-[4px] text-surface [&_svg]:size-4", tone === "corrosion" ? "bg-mod-corrosion" : "bg-mod-fatigue")}>
          <Icon />
        </span>
        <div className="min-w-0 flex-1">
          <h3 className="font-semibold">{title}</h3>
          <p className="text-xs text-muted-foreground">
            {what} · <span className="font-mono">{std}</span>
          </p>
        </div>
        <Button size="sm" onClick={onOpen}>
          Open
        </Button>
      </div>
      <div className="mx-4 rounded-[4px] border p-3">{children}</div>
      <div className="flex flex-1 flex-col gap-1 px-4 py-3">
        <p className="text-[13px] text-ink-2">{text}</p>
        {facts && <p className="text-xs text-muted-foreground">{facts}</p>}
      </div>
      <div className="grid grid-cols-3 gap-2 border-t px-4 py-3">
        {actions.map(([label, act]) => (
          <Button key={label} variant="outline" size="sm" onClick={act} className="truncate">
            {label}
          </Button>
        ))}
      </div>
    </article>
  );
}

function PlannedCard({ p }: { p: Planned }) {
  const Icon = p.icon;
  return (
    <article className="plan flex flex-col overflow-hidden rounded-md border border-dashed bg-muted/40">
      <div className="flex items-start gap-3 p-4 pb-3">
        <span className="grid size-7 shrink-0 place-items-center rounded-[4px] border border-dashed text-muted-foreground [&_svg]:size-4">
          <Icon />
        </span>
        <div className="min-w-0 flex-1">
          <h3 className="font-semibold text-ink-2">{p.title}</h3>
          <p className="text-xs text-muted-foreground">
            {p.what} · <span className="font-mono">{p.std}</span>
          </p>
        </div>
        <span className="t-label mt-1">Planned</span>
      </div>
      <div className="mx-4 rounded-[4px] border border-dashed p-3 opacity-80">
        <div dangerouslySetInnerHTML={{ __html: PLANNED_DRAWINGS[p.key] ?? "" }} />
        <p className="mt-2 text-[11px] text-muted-foreground" dangerouslySetInnerHTML={{ __html: PLANNED_CAPTIONS[p.key] ?? "" }} />
      </div>
      <p className="flex-1 px-4 py-3 text-[13px] text-muted-foreground">{p.text}</p>
      <p className="border-t border-dashed px-4 py-3 text-xs text-muted-foreground">Not in this version. It will appear here when released.</p>
    </article>
  );
}

function NothingYet({ text }: { text: string }) {
  return <p className="grid h-[200px] place-items-center px-6 text-center text-xs text-muted-foreground">{text}</p>;
}

/** The latest assessed scan's wall through the window that governs its lowest answer. */
function LatestScan({ row, go }: { row: ScanRow; go: (to: string) => void }) {
  const [state, setState] = useState<{ view: WindowView; check: string; tmin: number | null } | "loading" | "failed">("loading");
  const [probe, toggle] = useProbe();
  const assessmentId = row.assessment!.assessment_id;
  useEffect(() => {
    let stop = false;
    (async () => {
      const results = await fetchAssessmentResults(assessmentId);
      const lowest = results.checks.filter((c) => c.ran && c.remaining_life_years != null && c.window_num != null).sort((a, b) => a.remaining_life_years! - b.remaining_life_years!)[0];
      if (!lowest) throw new Error("no window");
      const view = await fetchWindow(assessmentId, lowest.check as CheckName, lowest.window_num!);
      const tr = view.values["tr"];
      if (!stop) setState({ view, check: lowest.check, tmin: typeof tr === "number" ? tr : null });
    })().catch(() => !stop && setState("failed"));
    return () => {
      stop = true;
    };
  }, [assessmentId]);

  return (
    <div className="flex flex-col gap-2">
      <div className="flex min-w-0 items-baseline gap-2 text-xs">
        <span className="t-label shrink-0">Latest</span>
        <button type="button" className="min-w-0 truncate text-link hover:underline" title={`Open ${row.scan.name}`} onClick={() => go(`/scans/${row.scan.id}/assessment`)}>
          {row.scan.name}
        </button>
        <span className="flex-1" />
        <span className="shrink-0 text-muted-foreground">{typeof state === "object" ? `Window ${state.view.window_num} · ` : ""}{ago(lastActivity(row))}</span>
      </div>
      {state === "loading" && <div className="h-[170px] animate-pulse rounded-[2px] bg-hover" />}
      {state === "failed" && <NothingYet text="This scan's window can't be drawn: its readings have changed since it was assessed." />}
      {typeof state === "object" && <WallProfile view={state.view} tmin={state.tmin} tnom={row.inputs ? row.inputs.nominal_wall_in * 25.4 : null} probe={probe} />}
      <div className="flex items-center gap-2 text-xs whitespace-nowrap">
        {typeof state === "object" && (
          <>
            <Button variant="ghost" size="icon" className="size-6 [&_svg]:size-3" title={probe.playing ? "Pause the probe" : "Walk the probe along the wall"} onClick={toggle}>
              {probe.playing ? <PauseBars /> : <Play />}
            </Button>
            <span className="font-mono tabular-nums">{probeMetres(state.view, probe)}</span>
            <span className="h-1 min-w-10 flex-1 overflow-hidden rounded-full bg-hover">
              <i className="block h-full bg-series-1" style={{ width: `${probe.at * 100}%` }} />
            </span>
          </>
        )}
        <span className={cn(typeof state !== "object" && "ml-auto")}>
          Lowest <b className={cn("font-mono font-medium", LEVEL_TEXT[row.lowest_level ?? ""])}>{years.format(row.lowest_remaining_life_years!)} y</b>
          {typeof state === "object" && ` · ${CHECK_NAME[state.check] ?? state.check}`}
        </span>
      </div>
    </div>
  );
}

const EXAMPLE: FlawShape = { a: 4.5, twoC: 12.1, p: 6.1, wall: 25.4, location: "EMB" };

type Growth = { years: number[]; a: number[]; twoC: number[]; steps: number[]; fronts: { year: number; i: number }[] };

const FRAMES = 60;   // the whole life plays in 60 steps of 0.1 s, evenly in years
const HOLD = 15;     // then holds at failure for 1.5 s

/** The growth history's step at each frame: evenly spaced in years, so the bar and the year move steadily. */
function frameSteps(yearsList: number[]): number[] {
  const life = yearsList[yearsList.length - 1] ?? 0;
  const steps: number[] = [];
  let i = 0;
  for (let f = 0; f <= FRAMES; f++) {
    const y = (life * f) / FRAMES;
    while (i < yearsList.length - 1 && yearsList[i]! < y) i++;
    steps.push(i);
  }
  return steps;
}

/** The history's step at each whole year (every few years for a long life, at most 60 fronts). */
function yearFronts(yearsList: number[]): { year: number; i: number }[] {
  const life = yearsList[yearsList.length - 1] ?? 0;
  const every = Math.max(1, Math.ceil(life / 60));
  const fronts: { year: number; i: number }[] = [];
  let i = 0;
  for (let y = every; y < life; y += every) {
    while (i < yearsList.length - 1 && yearsList[i]! < y) i++;
    fronts.push({ year: y, i });
  }
  return fronts;
}

/** Plays a crack's growth in about 6 s, holds at failure, then repeats; pausable. */
function useGrowthPlayer(on: boolean): [{ f: number; playing: boolean }, () => void] {
  const [s, setS] = useState({ t: 0, playing: true });
  useEffect(() => {
    if (!s.playing || !on) return;
    const timer = setInterval(() => setS((p) => ({ ...p, t: p.t + 1 > FRAMES + HOLD ? 0 : p.t + 1 })), 100);
    return () => clearInterval(timer);
  }, [s.playing, on]);
  return [{ f: Math.min(s.t, FRAMES), playing: s.playing }, () => setS((p) => ({ ...p, playing: !p.playing }))];
}

/** The latest flaw in its wall, growing year by year as its assessment found; an example until there is one. */
function LatestFlaw({ row, go }: { row: FlawRow | null; go: (to: string) => void }) {
  const shape: FlawShape = row
    ? { a: row.initial_a_mm!, twoC: row.initial_2c_mm!, p: row.embedment_p_mm ?? 0, wall: row.wall_thickness_mm!, location: row.crack_location ?? "EXT" }
    : EXAMPLE;
  const assessmentId = row?.answer?.assessment_id ?? null;
  const [growth, setGrowth] = useState<Growth | null>(null);
  useEffect(() => {
    setGrowth(null);
    if (!assessmentId) return;
    let stop = false;
    fetchGrowth(assessmentId).then(
      (g) => {
        if (!stop && g.years.length > 1) setGrowth({ years: g.years, a: g.a_mm, twoC: g.two_c_mm, steps: frameSteps(g.years), fronts: yearFronts(g.years) });
      },
      () => undefined,
    );
    return () => {
      stop = true;
    };
  }, [assessmentId]);
  const [play, toggle] = useGrowthPlayer(growth != null);
  const at = growth ? growth.steps[play.f]! : null;
  const now = growth && at != null ? { a: growth.a[at]!, twoC: growth.twoC[at]! } : undefined;
  const failed = growth != null && play.f === FRAMES;   // the end of its life (the history may repeat its last year)
  const embedded = shape.location === "EMB" || shape.location === "EPL";
  const a = now?.a ?? shape.a;
  const twoC = now?.twoC ?? shape.twoC;
  const p = shape.p + shape.a / 2 - a / 2;
  const answer = row?.answer;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex min-w-0 items-baseline gap-2 text-xs">
        <span className="t-label shrink-0">{row ? "Latest" : "Example"}</span>
        {row ? (
          <button type="button" className="min-w-0 truncate text-link hover:underline" onClick={() => go(`/flaws/${row.id}`)}>
            {row.name}
          </button>
        ) : (
          <span className="text-muted-foreground">an embedded flaw</span>
        )}
        <span className="flex-1" />
        <span className="shrink-0 text-muted-foreground">
          {LOCATION_LABEL[shape.location] ?? shape.location}
          {row ? ` · ${ago(answer?.created_at ?? row.created_at)}` : ""}
        </span>
      </div>
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3">
        <FlawDrawing
          shape={shape}
          now={now}
          longest={growth ? Math.max(...growth.twoC) : undefined}
          fronts={growth && at != null ? growth.fronts.filter((f) => f.i <= at).map((f) => ({ a: growth.a[f.i]!, twoC: growth.twoC[f.i]! })) : undefined}
          failed={failed}
        />
        <div className="self-center border-l pl-3">
          <dl className="dv">
            <dt title="Wall thickness">B</dt>
            <dd>{mm.format(shape.wall)}</dd>
            <dt title="Crack depth (embedded: its full height)">a</dt>
            <dd className={cn(failed && "text-rl-red")}>{mm.format(a)}</dd>
            <dt title="Crack length">2c</dt>
            <dd className={cn(failed && "text-rl-red")}>{mm.format(twoC)}</dd>
            <dt title="Embedded: distance from the surface to the crack">p</dt>
            <dd>{embedded ? mm.format(Math.max(0, p)) : "–"}</dd>
            <dt title="How far through the wall">a/B</dt>
            <dd>{ratio.format(a / shape.wall)}</dd>
            <dt title="The crack's aspect">a/2c</dt>
            <dd>{ratio.format(a / twoC)}</dd>
          </dl>
          <div className="dvu">mm</div>
        </div>
      </div>
      <div className="flex items-center gap-2 text-xs whitespace-nowrap">
        {growth && at != null && (
          <>
            <Button variant="ghost" size="icon" className="size-6 [&_svg]:size-3" title={play.playing ? "Pause the growth" : "Play the growth"} onClick={toggle}>
              {play.playing ? <PauseBars /> : <Play />}
            </Button>
            <span className="font-mono tabular-nums">Year {years.format(growth.years[at]!)}</span>
            <span className="h-1 min-w-10 flex-1 overflow-hidden rounded-full bg-hover">
              <i className="block h-full bg-series-1" style={{ width: `${(100 * play.f) / FRAMES}%` }} />
            </span>
          </>
        )}
        {answer ? (
          <span className={cn(!growth && "ml-auto")}>
            {failed ? (
              <b className="font-medium text-rl-red">{failureLabel(answer.failure_mode)}</b>
            ) : (
              <>
                Life <b className={cn("font-mono font-medium", LEVEL_TEXT[answer.level ?? ""])}>{answer.remaining_life_years == null ? "–" : `${years.format(answer.remaining_life_years)} y`}</b>
              </>
            )}
          </span>
        ) : (
          <span className="whitespace-normal text-muted-foreground">{row ? "Not assessed yet" : "Your latest flaw shows here once you add one."}</span>
        )}
      </div>
    </div>
  );
}

/** The recent jobs, read again every 2 s while one is running or waiting. */
function useJobs(): Job[] | null {
  const [jobs, setJobs] = useState<Job[] | null>(null);
  useEffect(() => {
    let stop = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const load = () =>
      data(api.GET("/api/jobs", { params: { query: { limit: 8 } } })).then(
        (all) => {
          if (stop) return;
          setJobs(all);
          if (all.some((j) => j.state === "running" || j.state === "queued")) timer = setTimeout(load, 2000);
        },
        () => !stop && setJobs([]),
      );
    void load();
    return () => {
      stop = true;
      clearTimeout(timer);
    };
  }, []);
  return jobs;
}


function Recent({ jobs, go }: { jobs: Job[] | null; go: (to: string) => void }) {
  return (
    <section className="overflow-hidden rounded-md border bg-surface">
      <h2 className="border-b px-4 py-2.5 text-sm font-semibold">Recent</h2>
      {jobs === null ? (
        <p className="px-4 py-3 text-muted-foreground">Loading…</p>
      ) : jobs.length === 0 ? (
        <p className="px-4 py-3 text-muted-foreground">No jobs yet: assessments, exports and packages show here.</p>
      ) : (
        <table className="w-full table-fixed text-[13px]">
          <colgroup>
            <col className="w-24" />
            <col />
            <col className="w-36" />
            <col className="w-28" />
          </colgroup>
          <tbody>
            {jobs.map((j) => (
              <tr key={j.id} onClick={() => openJob(j, go)} className={cn("border-b last:border-b-0", j.about && "cursor-pointer hover:bg-muted")}>
                <td className="w-24 px-4 py-2 font-mono text-xs whitespace-nowrap text-muted-foreground">{when(j.finished_at ?? j.created_at)}</td>
                <td className="max-w-0 py-2 pr-3">
                  <div className="truncate">{jobTitle(j)}</div>
                </td>
                <td className="py-2 pr-3 text-xs whitespace-nowrap text-muted-foreground">{jobOutcome(j)}</td>
                <td className="w-24 py-2 pr-4 text-right">
                  <span className={cn("rounded-[2px] px-1.5 py-0.5 text-xs", STATE_CHIP[j.state])}>{STATE_TEXT[j.state]}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

const STATE_TEXT: Record<Job["state"], string> = { queued: "Waiting", running: "Running", finished: "Done", cancelled: "Cancelled", stopped: "Stopped" };
const STATE_CHIP: Record<Job["state"], string> = {
  queued: "bg-link-soft text-link",
  running: "bg-link-soft text-link",
  finished: "bg-ok-soft text-ok",
  cancelled: "bg-muted text-ink-2",
  stopped: "bg-warning text-warning-foreground",
};

// What each kind of job did, in the past tense once finished
const KIND_TEXT: Record<string, [string, string]> = {
  batch_run: ["Assessing", "Assessed"],
  single_run: ["Assessing", "Assessed"],
  flaw_batch_run: ["Assessing", "Assessed"],
  fatigue_run: ["Assessing", "Assessed"],
  export_batch: ["Exporting", "Exported"],
  export_flaw_batch: ["Exporting", "Exported"],
  export_readings: ["Exporting", "Exported"],
  share: ["Sharing", "Shared"],
  share_flaws: ["Sharing", "Shared"],
  open_package: ["Opening", "Opened"],
  import_package: ["Importing", "Imported"],
  import_flaw_package: ["Importing", "Imported"],
};

function jobTitle(j: Job): string {
  const verbs = KIND_TEXT[j.kind];
  const name = j.name ?? j.kind.replace(/_/g, " ");
  if (!verbs) return name;
  return `${j.state === "running" || j.state === "queued" ? verbs[0] : verbs[1]} ${name}`;
}

function jobOutcome(j: Job): string {
  const parts = [`${count.format(j.done)} of ${count.format(j.total)}`];
  if (j.failed) parts.push(`${count.format(j.failed)} failed`);
  if (j.cancelled) parts.push(`${count.format(j.cancelled)} cancelled`);
  return j.total > 1 || j.failed || j.cancelled ? parts.join(" · ") : "";
}

function openJob(j: Job, go: (to: string) => void) {
  const a = j.about;
  if (!a) return;
  go(a.kind === "batch" ? `/batches/${a.id}` : a.kind === "flaw_batch" ? `/flaw-batches/${a.id}` : a.kind === "scan" ? `/scans/${a.id}/assessment` : `/flaws/${a.id}`);
}

function when(iso: string): string {
  const d = new Date(iso);
  const now = new Date();
  if (d.toDateString() === now.toDateString()) return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== now.getFullYear() ? { year: "numeric" } : {}) });
}

function pickFile(accept: string, one: (f: File) => void, multiple = false, many?: (all: File[]) => void) {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = accept;
  input.multiple = multiple;
  input.onchange = () => {
    const files = Array.from(input.files ?? []);
    if (many) many(files);
    else if (files[0]) one(files[0]);
  };
  input.click();
}

/** Pause as two plain bars (lucide's rounded pair reads as "00" this small). */
function PauseBars() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2.5} strokeLinecap="round" aria-hidden="true">
      <path d="M8 5v14M16 5v14" />
    </svg>
  );
}
