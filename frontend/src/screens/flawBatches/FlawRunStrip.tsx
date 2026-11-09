// A flaw batch's run: followed from its newest on opening, then every second
// while it is queued or running (the screen told each time more flaws finish,
// so their answers show); and the strip under the header saying how it goes,
// with Cancel, then how it went, until dismissed.
import { CircleAlert, CircleCheck, Loader2, Square, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";

import { cancelFlawBatchRun, fetchFlawBatchRun, fetchLatestFlawBatchRun, startFlawBatchRun, type FlawBatchRun } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import { isGoing, runFraction, runText } from "./flawBatch";

const POLL_MS = 1000;

export function useFlawBatchRun(batchId: string, onFinishedMore: () => void) {
  const [run, setRun] = useState<FlawBatchRun | null>(null);
  const tell = useRef(onFinishedMore);
  tell.current = onFinishedMore;
  const seen = useRef<number | null>(null);

  const take = useCallback((next: FlawBatchRun) => {
    const finished = next.done + next.failed;
    if (seen.current !== null && (finished !== seen.current || !isGoing(next))) tell.current();
    seen.current = isGoing(next) ? finished : null;
    setRun(next);
  }, []);

  useEffect(() => {
    let current = true;
    fetchLatestFlawBatchRun(batchId).then((r) => current && r && take(r), () => undefined);
    return () => {
      current = false;
    };
  }, [batchId, take]);

  const going = isGoing(run);
  const jobId = run?.job_id;
  useEffect(() => {
    if (!going || !jobId) return;
    let current = true;
    const timer = setInterval(() => {
      fetchFlawBatchRun(jobId).then((r) => current && take(r), () => undefined);   // a missed poll is tried again next second
    }, POLL_MS);
    return () => {
      current = false;
      clearInterval(timer);
    };
  }, [going, jobId, take]);

  async function start(flawIds?: string[]) {
    const started = await startFlawBatchRun(batchId, flawIds);
    seen.current = started.run.done + started.run.failed;
    setRun(started.run);
    return started;
  }

  async function cancel() {
    if (run) take(await cancelFlawBatchRun(run.job_id));
  }

  return { run, start, cancel, going };
}

type Props = { run: FlawBatchRun; batchName: string; onCancel: () => void; onDismiss: () => void };

export function FlawRunStrip({ run, batchName, onCancel, onDismiss }: Props) {
  const { text, detail } = runText(run, batchName);
  const going = isGoing(run);
  const bad = run.state === "interrupted" || (run.state === "done" && run.failed > 0);
  const Icon = going ? Loader2 : bad ? CircleAlert : run.state === "done" ? CircleCheck : CircleAlert;
  return (
    <div role="status" className={cn("relative shrink-0 border-b px-3 py-2", going ? "bg-accent text-accent-foreground" : bad ? "bg-warning text-warning-foreground" : "bg-surface")}>
      <div className="flex items-center gap-2">
        <Icon className={cn("size-4 shrink-0", going && "animate-spin")} />
        <span className="shrink-0 font-medium whitespace-nowrap tabular-nums">{text}</span>
        {detail ? (
          <span className="min-w-0 flex-1 truncate text-xs opacity-80" title={detail}>
            {detail}
          </span>
        ) : (
          <span className="flex-1" />
        )}
        {going ? (
          <Button variant="outline" size="sm" onClick={onCancel} disabled={run.stopping} title="Flaws not started aren't; a running one stops at its next report">
            <Square />
            {run.stopping ? "Stopping…" : "Cancel"}
          </Button>
        ) : (
          <Button variant="ghost" size="icon" className="size-7" title="Dismiss" onClick={onDismiss}>
            <X />
          </Button>
        )}
      </div>
      {run.state === "running" && (
        <div className="absolute inset-x-0 bottom-0 h-0.5 bg-primary/15" aria-hidden>
          <div className="h-full bg-primary transition-[width] duration-700" style={{ width: `${runFraction(run) * 100}%` }} />
        </div>
      )}
    </div>
  );
}
