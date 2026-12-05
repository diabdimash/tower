// Home (M9 slice 2): ways to start, the job running now, v1's work when there is some to bring in (M11), one panel per module (how its scans or
// flaws stand by remaining life, what needs assessing, its batches) and the recent jobs. The counts
// and levels come from the backend (/api/home), as a batch's summary does; a module added later
// gets a panel of its own.
import { AlertTriangle, FileSpreadsheet, Loader2, Package, Plus, ScanLine, Spline, Upload } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { useLocation } from "wouter";

import { api, data, importScan, type Schemas } from "@/api/client";
import { Button } from "@/components/ui/button";
import { leaveTo } from "@/lib/leaving";
import { openPackage } from "@/lib/openPackage";
import { useApi } from "@/lib/use-api";
import { cn } from "@/lib/utils";
import { ImportJointList } from "@/screens/flawBatches/ImportJointList";
import { failureLabel } from "@/screens/flaws/listState";
import { NewFlaw } from "@/screens/flaws/NewFlaw";
import { ACCEPT, Uploads, useImports } from "@/screens/imports";
import { V1Offer } from "@/screens/v1import/V1Offer";

type HomeData = Schemas["Home"];
type Job = Schemas["JobActivity"];
type Split = { red: number; amber: number; ok: number; rest: number };

const count = new Intl.NumberFormat("en-US");
const years = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const SHOWN = 5;   // batches listed per module

export function Home() {
  const [, navigate] = useLocation();
  const go = (to: string) => void leaveTo(navigate, to);
  const home = useApi(() => data(api.GET("/api/home")));
  const health = useApi(() => data(api.GET("/api/health")));
  const jobs = useJobs();
  const flawBatches = useApi(() => data(api.GET("/api/flaw-batches")));
  const [making, setMaking] = useState(false);
  const [joints, setJoints] = useState(false);
  const imports = useImports(importScan, home.reload);

  const folder = health.state === "ready" ? health.value.data_root.split(/[\\/]/).filter(Boolean).pop() : null;
  const running = jobs?.find((j) => j.state === "running" || j.state === "queued") ?? null;

  return (
    <div className="flex min-h-full flex-col">
      <header className="flex h-11 shrink-0 items-center gap-2 border-b bg-surface px-4">
        <b className="font-semibold">Home</b>
        {folder && <span className="font-mono text-xs text-muted-foreground" title={health.state === "ready" ? health.value.data_root : undefined}>{folder}</span>}
        <span className="flex-1" />
        <Button variant="outline" size="sm" onClick={() => pickFile(".corr,.flaw", (f) => openPackage({ file: f }))}>
          <Package />
          Open package…
        </Button>
      </header>

      <div className="mx-auto flex w-full max-w-[1200px] flex-col gap-5 p-6">
        <section aria-label="Start" className="grid grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-3">
          <Start icon={<Upload />} title="Import scans" text="CSV, Excel or DAQ files, as scans on their own" onClick={() => pickFile(ACCEPT, (f) => void imports.importFiles([f]), true, (all) => void imports.importFiles(all))} />
          <Start icon={<FileSpreadsheet />} title="Import joint list" text="One flaw per row, as a flaw batch" onClick={() => setJoints(true)} />
          <Start icon={<Plus />} title="New flaw" text="One crack, entered by hand" onClick={() => setMaking(true)} />
          <JobCard job={running} last={jobs?.[0] ?? null} onOpen={(j) => openJob(j, go)} />
        </section>
        {imports.uploads.length > 0 && <Uploads uploads={imports.uploads} busy={imports.busy} onClose={imports.clear} />}
        <V1Offer onImported={home.reload} />

        {home.state === "failed" && <p className="text-destructive">Couldn't load how the modules stand: {home.error.message}</p>}
        {home.state === "loading" && <p className="text-muted-foreground">Loading…</p>}
        {home.state === "ready" && (
          <section className="grid grid-cols-[repeat(auto-fit,minmax(460px,1fr))] items-start gap-4">
            <CorrosionPanel home={home.value} go={go} />
            <FatiguePanel home={home.value} go={go} />
          </section>
        )}

        <Recent jobs={jobs} go={go} />
      </div>

      {making && (
        <NewFlaw
          batches={flawBatches.state === "ready" ? flawBatches.value : []}
          batchId={null}
          count={home.state === "ready" ? home.value.fatigue.summary.flaws : 0}
          onClose={() => setMaking(false)}
          onMade={(id) => go(`/flaws/${id}`)}
        />
      )}
      {joints && <ImportJointList onClose={() => setJoints(false)} onImported={(b) => go(`/flaw-batches/${b.id}`)} />}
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

function Start({ icon, title, text, onClick }: { icon: ReactNode; title: string; text: string; onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} className="flex flex-col gap-1 rounded-md border bg-surface p-4 text-left hover:border-line-strong hover:bg-muted [&_svg]:size-4">
      <span className="flex items-center gap-2 font-medium">
        {icon}
        {title}
      </span>
      <span className="text-xs text-muted-foreground">{text}</span>
    </button>
  );
}

function JobCard({ job, last, onOpen }: { job: Job | null; last: Job | null; onOpen: (j: Job) => void }) {
  if (!job) {
    return (
      <div className="flex flex-col justify-center gap-1 rounded-md border border-dashed p-4 text-xs text-muted-foreground">
        <span className="text-sm text-ink-2">Nothing running</span>
        {last && <span className="truncate">Last: {jobTitle(last)} · {when(last.finished_at ?? last.created_at)}</span>}
      </div>
    );
  }
  const done = job.done + job.failed + job.cancelled;
  return (
    <button type="button" onClick={() => onOpen(job)} className="flex items-center gap-3 rounded-md border bg-surface p-4 text-left hover:bg-muted">
      <Loader2 className="size-4 shrink-0 animate-spin text-link" />
      <span className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="truncate font-medium">{jobTitle(job)}</span>
        <span className="text-xs text-muted-foreground">
          {job.state === "queued" ? "waiting to start" : `${count.format(done)} of ${count.format(job.total)}`}
        </span>
        <span className="h-1 overflow-hidden rounded-full bg-hover">
          <span className="block h-full bg-link" style={{ width: `${job.total ? (done / job.total) * 100 : 0}%` }} />
        </span>
      </span>
    </button>
  );
}

function CorrosionPanel({ home, go }: { home: HomeData; go: (to: string) => void }) {
  const c = home.corrosion;
  const s = c.summary;
  const batches = c.groups.filter((g) => g.id).length;
  const needs = [s.stale && `${s.stale} stale`, s.older_engine && `${s.older_engine} by an older engine`, s.failed && `${s.failed} failed`, s.not_assessed && `${s.not_assessed} never assessed`].filter(Boolean);
  return (
    <Module
      kind="corrosion"
      title="Corrosion"
      what={`Local metal loss · ${count.format(s.scans)} scans in ${count.format(batches)} ${batches === 1 ? "batch" : "batches"}`}
      open={{ label: "Open scans", to: "/scans" }}
      split={{ red: s.red, amber: s.amber, ok: s.ok, rest: s.scans - s.red - s.amber - s.ok }}
      restLabel={s.no_inputs === s.scans - s.red - s.amber - s.ok ? "without inputs" : "without an answer"}
      limits={home.limits}
      needs={s.needs_assessing > 0 ? `${count.format(s.needs_assessing)} ${s.needs_assessing === 1 ? "scan needs" : "scans need"} assessing: ${needs.join(", ")}` : null}
      head={["Batch", "Scans"]}
      rows={c.groups.slice(0, SHOWN).map((g) => ({
        key: g.id ?? "none",
        name: g.name,
        state: groupState([g.summary.stale && `${g.summary.stale} stale`, g.summary.failed && `${g.summary.failed} failed`, g.summary.older_engine && `${g.summary.older_engine} older engine`, g.summary.not_assessed && `${g.summary.not_assessed} not assessed`]),
        n: g.summary.scans,
        split: { red: g.summary.red, amber: g.summary.amber, ok: g.summary.ok, rest: g.summary.scans - g.summary.red - g.summary.amber - g.summary.ok },
        lowest: g.summary.lowest ? { years: g.summary.lowest.remaining_life_years, level: g.summary.lowest.level, of: g.summary.lowest.name } : null,
        to: g.id ? `/batches/${g.id}` : "/scans?batch=none",
      }))}
      foot={[c.groups.length > SHOWN && `${c.groups.length - SHOWN} more batches`, c.empty_batches > 0 && `${c.empty_batches} empty ${c.empty_batches === 1 ? "batch" : "batches"} not shown`]}
      go={go}
    />
  );
}

function FatiguePanel({ home, go }: { home: HomeData; go: (to: string) => void }) {
  const f = home.fatigue;
  const s = f.summary;
  const batches = f.groups.filter((g) => g.id).length;
  const needs = [s.stale && `${s.stale} stale`, s.older_engine && `${s.older_engine} by an older engine`, s.never && `${s.never} never assessed`].filter(Boolean);
  return (
    <Module
      kind="fatigue"
      title="Fatigue"
      what={`Crack growth · BS 7910 · ${count.format(s.flaws)} flaws in ${count.format(batches)} flaw ${batches === 1 ? "batch" : "batches"}`}
      open={{ label: "Open flaws", to: "/flaws" }}
      split={{ red: s.red, amber: s.amber, ok: s.ok, rest: s.flaws - s.red - s.amber - s.ok }}
      restLabel={s.not_ready === s.flaws - s.red - s.amber - s.ok ? "not ready" : "without an answer"}
      limits={home.limits}
      needs={s.needs_assessing > 0 ? `${count.format(s.needs_assessing)} ${s.needs_assessing === 1 ? "flaw needs" : "flaws need"} assessing: ${needs.join(", ")}` : null}
      head={["Flaw batch", "Flaws"]}
      rows={f.groups.slice(0, SHOWN).map((g) => ({
        key: g.id ?? "none",
        name: g.name,
        state: groupState([g.summary.stale && `${g.summary.stale} stale`, g.summary.older_engine && `${g.summary.older_engine} older engine`, g.summary.never && `${g.summary.never} not assessed`, g.summary.not_ready && `${g.summary.not_ready} not ready`]),
        n: g.summary.flaws,
        split: { red: g.summary.red, amber: g.summary.amber, ok: g.summary.ok, rest: g.summary.flaws - g.summary.red - g.summary.amber - g.summary.ok },
        lowest: g.summary.lowest ? { years: g.summary.lowest.remaining_life_years, level: g.summary.lowest.level, of: `${g.summary.lowest.name} · ${failureLabel(g.summary.lowest.failure_mode)}` } : null,
        to: g.id ? `/flaw-batches/${g.id}` : "/flaws",
      }))}
      foot={[f.groups.length > SHOWN && `${f.groups.length - SHOWN} more flaw batches`, f.empty_batches > 0 && `${f.empty_batches} empty flaw ${f.empty_batches === 1 ? "batch" : "batches"} not shown`]}
      go={go}
    />
  );
}

type Row = { key: string; name: string; state: string; n: number; split: Split; lowest: { years: number; level?: string | null; of: string } | null; to: string };

function Module(props: {
  kind: "corrosion" | "fatigue";
  title: string;
  what: string;
  open: { label: string; to: string };
  split: Split;
  restLabel: string;
  limits: HomeData["limits"];
  needs: string | null;
  head: [string, string];
  rows: Row[];
  foot: (string | false | 0)[];
  go: (to: string) => void;
}) {
  const { kind, title, what, open, split, restLabel, limits, needs, head, rows, foot, go } = props;
  const notes = foot.filter(Boolean);
  return (
    <article className="overflow-hidden rounded-md border bg-surface">
      <div className="flex items-center gap-3 p-4 pb-3">
        <span className={cn("grid size-8 shrink-0 place-items-center rounded-[4px] text-surface [&_svg]:size-4", kind === "corrosion" ? "bg-mod-corrosion" : "bg-mod-fatigue")}>
          {kind === "corrosion" ? <ScanLine /> : <Spline />}
        </span>
        <div className="min-w-0 flex-1">
          <h2 className="text-sm font-semibold">{title}</h2>
          <p className="truncate text-xs text-muted-foreground">{what}</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => go(open.to)}>
          {open.label}
        </Button>
      </div>
      <div className="px-4">
        <SplitBar split={split} className="h-2" />
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-2">
          <Key colour="bg-rl-red" n={split.red} text={`below ${limits.red_below} y`} />
          <Key colour="bg-rl-amber" n={split.amber} text={`below ${limits.amber_below} y`} />
          <Key colour="bg-rl-ok" n={split.ok} text={`${limits.amber_below} y or more`} />
          {split.rest > 0 && <Key colour="bg-line-strong" n={split.rest} text={restLabel} />}
        </div>
      </div>
      {needs && (
        <div className="mx-4 mt-3 flex items-center gap-2 rounded-[4px] bg-warning px-3 py-2 text-xs text-warning-foreground">
          <AlertTriangle className="size-3.5 shrink-0" />
          <span>{needs}. Open a batch to assess them.</span>
        </div>
      )}
      <table className="mt-3 w-full border-t text-[13px]">
        <thead>
          <tr className="border-b">
            <th className="t-label px-4 py-2 text-left">{head[0]}</th>
            <th className="t-label py-2 pr-3 text-right">{head[1]}</th>
            <th className="t-label w-24 py-2 pr-3 text-left">Life</th>
            <th className="t-label w-[40%] py-2 pr-4 text-left">Lowest</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.key} onClick={() => go(r.to)} className="cursor-pointer border-b last:border-b-0 hover:bg-muted">
              <td className="max-w-0 px-4 py-2">
                <div className="truncate font-medium">{r.name}</div>
                <div className="truncate text-xs text-muted-foreground">{r.state}</div>
              </td>
              <td className="py-2 pr-3 text-right font-mono tabular-nums">{count.format(r.n)}</td>
              <td className="py-2 pr-3">
                <SplitBar split={r.split} className="h-1.5 w-20" />
              </td>
              <td className="max-w-0 py-2 pr-4">
                {r.lowest ? (
                  <div className="flex min-w-0 items-baseline gap-2">
                    <span className={cn("shrink-0 font-mono tabular-nums", LEVEL_TEXT[r.lowest.level ?? ""] ?? "")}>{years.format(r.lowest.years)} y</span>
                    <span className="truncate text-xs text-muted-foreground">{r.lowest.of}</span>
                  </div>
                ) : (
                  <span className="text-xs text-muted-foreground">no answers</span>
                )}
              </td>
            </tr>
          ))}
          {rows.length === 0 && (
            <tr>
              <td colSpan={4} className="px-4 py-6 text-center text-muted-foreground">
                Nothing here yet.
              </td>
            </tr>
          )}
        </tbody>
      </table>
      {notes.length > 0 && <div className="border-t px-4 py-2 text-xs text-muted-foreground">{notes.join(" · ")}</div>}
    </article>
  );
}

const LEVEL_TEXT: Record<string, string> = { red: "text-rl-red", amber: "text-rl-amber", ok: "text-foreground" };

function SplitBar({ split, className }: { split: Split; className?: string }) {
  const total = split.red + split.amber + split.ok + split.rest;
  if (!total) return <div className={cn("rounded-full bg-hover", className)} />;
  const parts: [number, string][] = [
    [split.red, "bg-rl-red"],
    [split.amber, "bg-rl-amber"],
    [split.ok, "bg-rl-ok"],
    [split.rest, "bg-line-strong"],
  ];
  return (
    <div className={cn("flex gap-0.5 overflow-hidden rounded-[2px]", className)} role="img" aria-label={`${split.red} red, ${split.amber} amber, ${split.ok} ok, ${split.rest} without an answer`}>
      {parts.map(([n, colour]) => n > 0 && <span key={colour} className={cn("h-full", colour)} style={{ flex: `${n} 1 0`, minWidth: 3 }} />)}
    </div>
  );
}

function Key({ colour, n, text }: { colour: string; n: number; text: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 whitespace-nowrap">
      <span className={cn("size-2 rounded-[2px]", colour)} />
      <b className="font-mono font-medium tabular-nums">{count.format(n)}</b>
      {text}
    </span>
  );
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

function groupState(parts: (string | false | 0)[]): string {
  const shown = parts.filter(Boolean);
  return shown.length ? shown.join(" · ") : "up to date";
}
