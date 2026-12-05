// Bringing in v1's work (M11 slice 2, ADR 0004). The dialog first says what the v1 folder would bring
// across - each kind of thing, how much of it is here already, and what won't come across and why -
// without writing anything. Bring in starts it: presets and batches at once, scans and flaws in the
// background, with progress. At the end it names what came across and what couldn't. v1's folder is
// only read, and bringing it in again later picks up only what is new.
import { AlertTriangle, History, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { useLocation } from "wouter";

import { ApiFailure, fetchV1Import, fetchV1Offer, startV1Import, type V1ImportOffer, type V1ImportRun } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { cn } from "@/lib/utils";
import { Section } from "@/screens/packages/PackageParts";

import { hereText, newText, partLabel, runText } from "./v1ImportText";

type State =
  | { state: "reading" }
  | { state: "failed"; why: string }
  | { state: "ready"; offer: V1ImportOffer }
  | { state: "starting"; offer: V1ImportOffer }
  | { state: "importing"; offer: V1ImportOffer; run: V1ImportRun }
  | { state: "done"; offer: V1ImportOffer; run: V1ImportRun };

const POLL_MS = 500;
const count = new Intl.NumberFormat("en-GB");
const why = (e: unknown) => (e instanceof ApiFailure ? e.body.detail : (e as Error).message);
const wait = () => new Promise((r) => setTimeout(r, POLL_MS));

type Props = {
  folder: string | null;   // null: v1's own data folder on this machine
  onClose: () => void;
  onImported: () => void;
};

export function V1ImportDialog({ folder, onClose, onImported }: Props) {
  const [state, setState] = useState<State>({ state: "reading" });
  const [, navigate] = useLocation();

  useEffect(() => {
    let live = true;
    fetchV1Offer(folder).then(
      (offer) => live && setState(offer.found ? { state: "ready", offer } : { state: "failed", why: `${offer.folder} can't be brought in: ${offer.why_not}` }),
      (e: unknown) => live && setState({ state: "failed", why: why(e) }),
    );
    return () => {
      live = false;
    };
  }, [folder]);

  async function go() {
    if (state.state !== "ready") return;
    const { offer } = state;
    setState({ state: "starting", offer });
    try {
      let run = await startV1Import(offer.folder);
      while (run.state === "working") {
        setState({ state: "importing", offer, run });
        await wait();
        run = await fetchV1Import(run.job_id);
      }
      setState({ state: "done", offer, run });
      onImported();
    } catch (e) {
      setState({ state: "failed", why: why(e) });
    }
  }

  const offer = "offer" in state ? state.offer : null;
  const run = state.state === "importing" || state.state === "done" ? state.run : null;
  const busy = state.state === "starting" || state.state === "importing";
  const open = (to: string) => {
    onClose();
    navigate(to);
  };

  return (
    <Dialog
      title="Bring in v1's work"
      subtitle={<span className="font-mono" title={offer?.folder ?? folder ?? undefined}>{offer?.folder ?? folder ?? "v1's data folder on this machine"}</span>}
      icon={
        <span className="grid size-8 shrink-0 place-items-center rounded-[4px] bg-foreground text-background [&_svg]:size-4">
          <History />
        </span>
      }
      onClose={onClose}
      closable={!busy}
      className="w-[46rem] max-w-[calc(100vw-2rem)]"
      footer={
        state.state === "done" ? (
          <>
            {state.run.came_across.some((i) => i.kind === "scan") && (
              <Button variant="outline" onClick={() => open("/scans")}>
                Open Scans
              </Button>
            )}
            {state.run.came_across.some((i) => i.kind === "flaw") && (
              <Button variant="outline" onClick={() => open("/flaws")}>
                Open Flaws
              </Button>
            )}
            <Button onClick={onClose}>Close</Button>
          </>
        ) : (
          <>
            {offer && state.state === "ready" && (
              <span className="mr-auto min-w-0 truncate text-xs text-muted-foreground">
                {offer.new ? `Brings in ${newText(offer)}.` : "Everything in it is here already."}
              </span>
            )}
            <Button variant="outline" onClick={onClose} disabled={busy}>
              {state.state === "failed" ? "Close" : "Cancel"}
            </Button>
            {state.state !== "failed" && (
              <Button onClick={() => void go()} disabled={state.state !== "ready" || !offer?.new}>
                {busy && <Loader2 className="animate-spin" />}
                {state.state === "importing" ? `Bringing in ${count.format(state.run.done)} of ${count.format(state.run.total)}` : state.state === "starting" ? "Starting…" : "Bring in"}
              </Button>
            )}
          </>
        )
      }
    >
      <div className="flex flex-col gap-4 text-sm">
        {state.state === "reading" && (
          <p className="flex items-center gap-2 text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Reading v1's folder…
          </p>
        )}
        {state.state === "failed" && (
          <p role="alert" className="flex items-start gap-2 text-destructive">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" />
            {state.why}
          </p>
        )}

        {offer && (
          <>
            <dl className="grid grid-cols-3 overflow-hidden rounded-md border">
              {offer.parts.map((p, i) => (
                <div key={p.what} className={cn("px-3 py-2", i % 3 && "border-l", i >= 3 && "border-t")}>
                  <dt className="text-xs text-muted-foreground">{partLabel(p.what)}</dt>
                  <dd className={cn("font-mono text-lg font-semibold tabular-nums", p.count === p.here && "text-muted-foreground")}>{count.format(p.count - p.here)}</dd>
                  <dd className="text-xs text-muted-foreground">{hereText(p)}</dd>
                </div>
              ))}
            </dl>
            {state.state === "ready" && (
              <p className="text-xs leading-5 text-muted-foreground">
                Scans come with their readings, current inputs and the answers v1 showed; flaws with their inputs, stress histogram and v1's answer. v1's folder is
                only read: it stays as it is, and v1 keeps working on it. What came across before is not brought again.
              </p>
            )}
            {offer.left_out.length > 0 && state.state !== "done" && (
              <Section title={`Won't come across (${offer.left_out.length})`}>
                <Names lines={offer.left_out} tone="amber" />
              </Section>
            )}
            {offer.notes.length > 0 && state.state === "ready" && (
              <details className="text-[13px]">
                <summary className="t-label cursor-pointer">Preset values not carried over ({offer.notes.length})</summary>
                <Names lines={offer.notes} tone="muted" />
              </details>
            )}
          </>
        )}

        {run && state.state === "importing" && (
          <div className="flex flex-col gap-1.5" role="status">
            <div className="h-1.5 overflow-hidden rounded-full bg-muted">
              <div className="h-full bg-link transition-[width]" style={{ width: `${run.total ? (100 * run.done) / run.total : 0}%` }} />
            </div>
            <p className="text-xs text-muted-foreground">
              {count.format(run.done)} of {count.format(run.total)} scans and flaws{run.failures.length ? ` · ${run.failures.length} couldn't come across` : ""}
            </p>
          </div>
        )}

        {state.state === "done" && (
          <>
            <p role="status" className={cn("rounded-md px-3 py-2 font-medium", state.run.failures.length ? "bg-rl-amber-soft" : "bg-ok-soft")}>
              {runText(state.run)}
            </p>
            {state.run.came_across.length > 0 && (
              <Section title={`Came across (${state.run.came_across.length})`}>
                <ul className="max-h-56 overflow-y-auto rounded-md border text-[13px]">
                  {state.run.came_across.map((i) => (
                    <li key={i.id} className="border-b last:border-0">
                      <button type="button" className="flex w-full items-center gap-2 px-2.5 py-1 text-left hover:bg-hover" onClick={() => open(`/${i.kind === "scan" ? "scans" : "flaws"}/${i.id}`)}>
                        <span className="t-label w-9 shrink-0">{i.kind}</span>
                        <span className="truncate">{i.name}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </Section>
            )}
            {(state.run.failures.length > 0 || state.offer.left_out.length > 0) && (
              <Section title={`Couldn't come across (${state.run.failures.length + state.offer.left_out.length})`}>
                <Names lines={[...state.run.failures.map((f) => `${f.name}: ${f.error}`), ...state.offer.left_out]} tone="amber" />
              </Section>
            )}
          </>
        )}
      </div>
    </Dialog>
  );
}

function Names({ lines, tone }: { lines: string[]; tone: "amber" | "muted" }) {
  return (
    <ul className="flex max-h-40 flex-col gap-1 overflow-y-auto text-[13px]">
      {lines.map((l, i) => (
        <li key={`${i}-${l}`} className="flex items-start gap-2">
          <span className={cn("mt-1.5 size-1.5 shrink-0 rounded-full", tone === "amber" ? "bg-rl-amber" : "bg-muted-foreground/50")} />
          <span className="min-w-0 break-words">{l}</span>
        </li>
      ))}
    </ul>
  );
}
